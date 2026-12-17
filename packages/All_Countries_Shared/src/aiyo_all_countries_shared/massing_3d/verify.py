"""Pure-stdlib PNG and glTF 2.0 binary verifiers plus synthetic preview fixtures.

No third-party libraries or renderer dependencies (Ports & Adapters standard).
"""

import json
import math
import struct
import zlib

from .domain import Floor, Model

_PNG_MAGIC = b'\x89PNG\r\n\x1a\n'
_PNG_VALID_DEPTHS = {
    0: (1, 2, 4, 8, 16),
    2: (8, 16),
    3: (1, 2, 4, 8),
    4: (8, 16),
    6: (8, 16),
}
_PNG_CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}

_GLB_MAGIC = b'glTF'
_GLB_CHUNK_JSON = 0x4E4F534A
_GLB_CHUNK_BIN = 0x004E4942


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _unfilter_scanlines(raw: bytes, width: int, height: int, bpp: int) -> list[bytes]:
    stride = width * bpp
    expected = height * (1 + stride)
    if len(raw) != expected:
        raise ValueError(f'PNG IDAT length mismatch: expected {expected}, got {len(raw)}')

    rows: list[bytes] = []
    prev = bytes(stride)
    pos = 0
    for _ in range(height):
        flt = raw[pos]
        pos += 1
        line = raw[pos:pos + stride]
        pos += stride
        if flt == 0:
            recon = line
        elif flt == 1:
            out = bytearray(stride)
            for i in range(stride):
                a = out[i - bpp] if i >= bpp else 0
                out[i] = (line[i] + a) & 0xFF
            recon = bytes(out)
        elif flt == 2:
            out = bytearray(stride)
            for i in range(stride):
                out[i] = (line[i] + prev[i]) & 0xFF
            recon = bytes(out)
        elif flt == 3:
            out = bytearray(stride)
            for i in range(stride):
                a = out[i - bpp] if i >= bpp else 0
                out[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
            recon = bytes(out)
        elif flt == 4:
            out = bytearray(stride)
            for i in range(stride):
                a = out[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                out[i] = (line[i] + _paeth(a, b, c)) & 0xFF
            recon = bytes(out)
        else:
            raise ValueError(f'unsupported PNG scanline filter type: {flt}')
        rows.append(recon)
        prev = recon
    return rows


def _classify_marker(r: int, g: int, b: int) -> str | None:
    if r >= 120 and r > g * 1.5 and r > b * 1.5:
        return 'red'
    if b >= 120 and b > r * 1.5 and b > g * 1.5:
        return 'blue'
    if g >= 120 and g > r * 1.4 and g > b * 1.4:
        return 'green'
    if r >= 120 and g >= 120 and b < min(r, g) * 0.65 and abs(r - g) <= max(r, g) * 0.35:
        return 'yellow'
    return None


def verify_png(data: bytes) -> dict:
    """Validate a PNG byte stream and extract dimensions, monochrome, and quadrant stats."""
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise ValueError('PNG input must be bytes-like')
    buf = bytes(data)
    if len(buf) < 8 or buf[:8] != _PNG_MAGIC:
        raise ValueError('invalid PNG signature')

    offset = 8
    total = len(buf)
    ihdr: tuple[int, int, int, int, int, int, int] | None = None
    idat_parts: list[bytes] = []
    iend_seen = False

    while offset < total:
        if offset + 12 > total:
            raise ValueError('truncated PNG chunk header')
        length, chunk_type = struct.unpack_from('>I4s', buf, offset)
        data_start = offset + 8
        data_end = data_start + length
        crc_end = data_end + 4
        if crc_end > total:
            raise ValueError(f'truncated PNG chunk {chunk_type!r}')
        chunk_data = buf[data_start:data_end]
        stored_crc = struct.unpack_from('>I', buf, data_end)[0]
        actual_crc = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
        if actual_crc != stored_crc:
            raise ValueError(f'PNG CRC mismatch in chunk {chunk_type!r}')

        if ihdr is None:
            if chunk_type != b'IHDR' or length != 13:
                raise ValueError('first PNG chunk must be 13-byte IHDR')
            ihdr = struct.unpack('>IIBBBBB', chunk_data)
        elif chunk_type == b'IHDR':
            raise ValueError('duplicate IHDR chunk')
        elif chunk_type == b'IDAT':
            idat_parts.append(chunk_data)
        elif chunk_type == b'IEND':
            if length != 0:
                raise ValueError('IEND chunk must be empty')
            iend_seen = True
            offset = crc_end
            break

        offset = crc_end

    if ihdr is None:
        raise ValueError('missing IHDR chunk')
    if not iend_seen:
        raise ValueError('missing IEND chunk')
    if not idat_parts:
        raise ValueError('missing IDAT chunk')

    width, height, bit_depth, color_type, compression, filter_method, interlace = ihdr
    if width <= 0 or height <= 0:
        raise ValueError('PNG dimensions must be positive')
    if compression != 0 or filter_method != 0 or interlace not in (0, 1):
        raise ValueError('unsupported PNG header method or interlace value')
    if color_type not in _PNG_VALID_DEPTHS or bit_depth not in _PNG_VALID_DEPTHS[color_type]:
        raise ValueError(f'invalid PNG color_type/bit_depth: {color_type}/{bit_depth}')

    try:
        raw = zlib.decompress(b''.join(idat_parts))
    except zlib.error as exc:
        raise ValueError('corrupt PNG IDAT zlib stream') from exc

    result: dict = {
        'width': width,
        'height': height,
        'color_type': color_type,
        'bit_depth': bit_depth,
        'interlace': interlace,
        'non_monochrome': None,
        'quadrant_colors': None,
        'marker_colors': None,
        'quadrant_markers': None,
    }

    if interlace == 0 and bit_depth == 8 and color_type in (2, 6):
        bpp = 3 if color_type == 2 else 4
        rows = _unfilter_scanlines(raw, width, height, bpp)
        mid_x = width // 2
        mid_y = height // 2

        first_rgb: tuple[int, int, int] | None = None
        non_monochrome = False
        q_sums = {
            'top_left': [0, 0, 0, 0],
            'top_right': [0, 0, 0, 0],
            'bottom_left': [0, 0, 0, 0],
            'bottom_right': [0, 0, 0, 0],
        }
        q_markers: dict[str, set[str]] = {
            'top_left': set(),
            'top_right': set(),
            'bottom_left': set(),
            'bottom_right': set(),
        }
        all_markers = {'red': False, 'blue': False, 'green': False, 'yellow': False}

        for y, row in enumerate(rows):
            top = y < mid_y
            q_left = 'top_left' if top else 'bottom_left'
            q_right = 'top_right' if top else 'bottom_right'
            ql_sum = q_sums[q_left]
            qr_sum = q_sums[q_right]
            ql_mk = q_markers[q_left]
            qr_mk = q_markers[q_right]

            for x in range(width):
                idx = x * bpp
                r = row[idx]
                g = row[idx + 1]
                b = row[idx + 2]
                if first_rgb is None:
                    first_rgb = (r, g, b)
                elif not non_monochrome and (r != first_rgb[0] or g != first_rgb[1] or b != first_rgb[2]):
                    non_monochrome = True

                if x < mid_x:
                    ql_sum[0] += r
                    ql_sum[1] += g
                    ql_sum[2] += b
                    ql_sum[3] += 1
                    mk = _classify_marker(r, g, b)
                    if mk is not None:
                        ql_mk.add(mk)
                        all_markers[mk] = True
                else:
                    qr_sum[0] += r
                    qr_sum[1] += g
                    qr_sum[2] += b
                    qr_sum[3] += 1
                    mk = _classify_marker(r, g, b)
                    if mk is not None:
                        qr_mk.add(mk)
                        all_markers[mk] = True

        result['non_monochrome'] = non_monochrome
        result['quadrant_colors'] = {
            name: (
                [round(s[0] / s[3], 2), round(s[1] / s[3], 2), round(s[2] / s[3], 2)]
                if s[3] > 0 else None
            )
            for name, s in q_sums.items()
        }
        result['marker_colors'] = all_markers
        result['quadrant_markers'] = {name: sorted(vals) for name, vals in q_markers.items()}
    elif interlace == 0:
        stride = (width * _PNG_CHANNELS[color_type] * bit_depth + 7) // 8
        expected = height * (1 + stride)
        if len(raw) != expected:
            raise ValueError(f'PNG IDAT length mismatch: expected {expected}, got {len(raw)}')

    return result


def _is_finite_number(value) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _mat4_identity() -> list[float]:
    return [
        1.0, 0.0, 0.0, 0.0,
        0.0, 1.0, 0.0, 0.0,
        0.0, 0.0, 1.0, 0.0,
        0.0, 0.0, 0.0, 1.0,
    ]


def _mat4_mul(a: list[float], b: list[float]) -> list[float]:
    """Multiply two column-major 4x4 matrices (glTF convention)."""
    out = [0.0] * 16
    for col in range(4):
        for row in range(4):
            out[col * 4 + row] = (
                a[0 * 4 + row] * b[col * 4 + 0]
                + a[1 * 4 + row] * b[col * 4 + 1]
                + a[2 * 4 + row] * b[col * 4 + 2]
                + a[3 * 4 + row] * b[col * 4 + 3]
            )
    return out


def _node_local_matrix(node: dict) -> list[float]:
    if 'matrix' in node:
        mat = node['matrix']
        if not isinstance(mat, list) or len(mat) != 16 or not all(_is_finite_number(v) for v in mat):
            raise ValueError('invalid glTF node matrix')
        return [float(v) for v in mat]

    tx, ty, tz = 0.0, 0.0, 0.0
    if 'translation' in node:
        t = node['translation']
        if not isinstance(t, list) or len(t) != 3 or not all(_is_finite_number(v) for v in t):
            raise ValueError('invalid glTF node translation')
        tx, ty, tz = float(t[0]), float(t[1]), float(t[2])

    qx, qy, qz, qw = 0.0, 0.0, 0.0, 1.0
    if 'rotation' in node:
        q = node['rotation']
        if not isinstance(q, list) or len(q) != 4 or not all(_is_finite_number(v) for v in q):
            raise ValueError('invalid glTF node rotation')
        qx, qy, qz, qw = float(q[0]), float(q[1]), float(q[2]), float(q[3])

    sx, sy, sz = 1.0, 1.0, 1.0
    if 'scale' in node:
        s = node['scale']
        if not isinstance(s, list) or len(s) != 3 or not all(_is_finite_number(v) for v in s):
            raise ValueError('invalid glTF node scale')
        sx, sy, sz = float(s[0]), float(s[1]), float(s[2])

    # Column-major T * R * S matrix.
    r00 = 1.0 - 2.0 * (qy * qy + qz * qz)
    r01 = 2.0 * (qx * qy - qz * qw)
    r02 = 2.0 * (qx * qz + qy * qw)
    r10 = 2.0 * (qx * qy + qz * qw)
    r11 = 1.0 - 2.0 * (qx * qx + qz * qz)
    r12 = 2.0 * (qy * qz - qx * qw)
    r20 = 2.0 * (qx * qz - qy * qw)
    r21 = 2.0 * (qy * qz + qx * qw)
    r22 = 1.0 - 2.0 * (qx * qx + qy * qy)

    return [
        r00 * sx, r10 * sx, r20 * sx, 0.0,
        r01 * sy, r11 * sy, r21 * sy, 0.0,
        r02 * sz, r12 * sz, r22 * sz, 0.0,
        tx, ty, tz, 1.0,
    ]


def _transform_point(m: list[float], x: float, y: float, z: float) -> tuple[float, float, float]:
    return (
        m[0] * x + m[4] * y + m[8] * z + m[12],
        m[1] * x + m[5] * y + m[9] * z + m[13],
        m[2] * x + m[6] * y + m[10] * z + m[14],
    )


def _compute_world_matrices(nodes: list[dict]) -> list[list[float]]:
    n = len(nodes)
    local_mats = [_node_local_matrix(node) for node in nodes]
    parents: dict[int, int] = {}
    for parent_idx, node in enumerate(nodes):
        children = node.get('children') or []
        if not isinstance(children, list):
            raise ValueError('invalid glTF node children')
        for child_idx in children:
            if type(child_idx) is not int or not 0 <= child_idx < n:
                raise ValueError('glTF node child index out of range')
            if child_idx in parents:
                raise ValueError('glTF node has multiple parents')
            parents[child_idx] = parent_idx

    world: list[list[float] | None] = [None] * n

    def resolve(idx: int, visiting: set[int]) -> list[float]:
        if world[idx] is not None:
            return world[idx]  # type: ignore[return-value]
        if idx in visiting:
            raise ValueError('cycle in glTF node hierarchy')
        visiting.add(idx)
        parent = parents.get(idx)
        if parent is None:
            mat = local_mats[idx]
        else:
            mat = _mat4_mul(resolve(parent, visiting), local_mats[idx])
        visiting.remove(idx)
        world[idx] = mat
        return mat

    return [resolve(i, set()) for i in range(n)]


def verify_glb(data: bytes) -> dict:
    """Validate a glTF 2.0 binary (GLB) buffer and return scene counts and bounds."""
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise ValueError('GLB input must be bytes-like')
    buf = bytes(data)
    if len(buf) < 20:
        raise ValueError('GLB data too short')

    magic, version, total_length = struct.unpack_from('<4sII', buf, 0)
    if magic != _GLB_MAGIC:
        raise ValueError('invalid GLB magic')
    if version != 2:
        raise ValueError(f'unsupported GLB version: {version}')
    if total_length != len(buf):
        raise ValueError(f'GLB length mismatch: header={total_length}, actual={len(buf)}')

    offset = 12
    json_chunk: bytes | None = None
    bin_chunk_len: int | None = None
    chunk_index = 0

    while offset < total_length:
        if offset + 8 > total_length:
            raise ValueError('truncated GLB chunk header')
        chunk_len, chunk_type = struct.unpack_from('<II', buf, offset)
        payload_start = offset + 8
        payload_end = payload_start + chunk_len
        if payload_end > total_length:
            raise ValueError('truncated GLB chunk payload')
        if chunk_index == 0:
            if chunk_type != _GLB_CHUNK_JSON:
                raise ValueError('first GLB chunk must be JSON')
            json_chunk = buf[payload_start:payload_end]
        elif chunk_type == _GLB_CHUNK_BIN:
            if bin_chunk_len is not None:
                raise ValueError('duplicate GLB BIN chunk')
            bin_chunk_len = chunk_len
        offset = payload_end
        chunk_index += 1

    if json_chunk is None:
        raise ValueError('missing GLB JSON chunk')

    try:
        doc = json.loads(json_chunk.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError('invalid GLB JSON chunk') from exc
    if not isinstance(doc, dict):
        raise ValueError('GLB JSON root must be an object')

    asset = doc.get('asset')
    if asset is not None:
        if not isinstance(asset, dict) or not str(asset.get('version', '')).startswith('2.'):
            raise ValueError('invalid glTF asset version')

    buffers = doc.get('buffers') or []
    if not isinstance(buffers, list):
        raise ValueError('invalid glTF buffers')
    for buffer_def in buffers:
        if isinstance(buffer_def, dict) and 'uri' not in buffer_def:
            byte_length = buffer_def.get('byteLength')
            if type(byte_length) is not int or byte_length < 0:
                raise ValueError('invalid glTF embedded buffer byteLength')
            if bin_chunk_len is None or bin_chunk_len < byte_length:
                raise ValueError('GLB BIN chunk missing or shorter than buffer byteLength')

    meshes = doc.get('meshes')
    accessors = doc.get('accessors')
    if not isinstance(meshes, list) or not meshes:
        raise ValueError('GLB must contain at least one mesh')
    if not isinstance(accessors, list) or not accessors:
        raise ValueError('GLB must contain at least one accessor')

    nodes = doc.get('nodes') or []
    cameras = doc.get('cameras') or []
    if not isinstance(nodes, list) or not isinstance(cameras, list):
        raise ValueError('invalid glTF nodes or cameras list')

    mesh_bounds: dict[int, tuple[list[float], list[float]]] = {}
    position_count = 0

    for mesh_idx, mesh in enumerate(meshes):
        if not isinstance(mesh, dict):
            raise ValueError(f'invalid mesh entry at index {mesh_idx}')
        primitives = mesh.get('primitives')
        if not isinstance(primitives, list) or not primitives:
            continue
        m_min = [math.inf, math.inf, math.inf]
        m_max = [-math.inf, -math.inf, -math.inf]
        has_pos = False
        for prim in primitives:
            if not isinstance(prim, dict):
                raise ValueError(f'invalid primitive in mesh {mesh_idx}')
            attrs = prim.get('attributes')
            if not isinstance(attrs, dict) or 'POSITION' not in attrs:
                continue
            acc_idx = attrs['POSITION']
            if type(acc_idx) is not int or not 0 <= acc_idx < len(accessors):
                raise ValueError(f'invalid POSITION accessor index: {acc_idx!r}')
            acc = accessors[acc_idx]
            if not isinstance(acc, dict) or acc.get('type') != 'VEC3':
                raise ValueError(f'POSITION accessor {acc_idx} must be VEC3')
            a_min = acc.get('min')
            a_max = acc.get('max')
            if (
                not isinstance(a_min, list) or len(a_min) != 3
                or not isinstance(a_max, list) or len(a_max) != 3
                or not all(_is_finite_number(v) for v in a_min)
                or not all(_is_finite_number(v) for v in a_max)
            ):
                raise ValueError(f'POSITION accessor {acc_idx} missing finite 3D min/max')
            for axis in range(3):
                if a_min[axis] > a_max[axis]:
                    raise ValueError(f'POSITION accessor {acc_idx} has min > max')
                m_min[axis] = min(m_min[axis], float(a_min[axis]))
                m_max[axis] = max(m_max[axis], float(a_max[axis]))
            has_pos = True
            position_count += 1
        if has_pos:
            mesh_bounds[mesh_idx] = (m_min, m_max)

    if position_count == 0 or not mesh_bounds:
        raise ValueError('GLB contains no valid POSITION accessors')

    g_min = [math.inf, math.inf, math.inf]
    g_max = [-math.inf, -math.inf, -math.inf]

    world_mats = _compute_world_matrices(nodes) if nodes else []
    instantiated = False
    for node_idx, node in enumerate(nodes):
        if not isinstance(node, dict) or 'mesh' not in node:
            continue
        mesh_idx = node['mesh']
        if type(mesh_idx) is not int or not 0 <= mesh_idx < len(meshes):
            raise ValueError(f'glTF node {node_idx} references invalid mesh {mesh_idx!r}')
        if mesh_idx not in mesh_bounds:
            continue
        instantiated = True
        m_min, m_max = mesh_bounds[mesh_idx]
        mat = world_mats[node_idx]
        for x in (m_min[0], m_max[0]):
            for y in (m_min[1], m_max[1]):
                for z in (m_min[2], m_max[2]):
                    px, py, pz = _transform_point(mat, x, y, z)
                    g_min[0] = min(g_min[0], px)
                    g_min[1] = min(g_min[1], py)
                    g_min[2] = min(g_min[2], pz)
                    g_max[0] = max(g_max[0], px)
                    g_max[1] = max(g_max[1], py)
                    g_max[2] = max(g_max[2], pz)

    if not instantiated:
        for m_min, m_max in mesh_bounds.values():
            for axis in range(3):
                g_min[axis] = min(g_min[axis], m_min[axis])
                g_max[axis] = max(g_max[axis], m_max[axis])

    extents = [g_max[i] - g_min[i] for i in range(3)]
    return {
        'version': version,
        'mesh_count': len(meshes),
        'node_count': len(nodes),
        'camera_count': len(cameras),
        'bounds_min': g_min,
        'bounds_max': g_max,
        'extents': extents,
        'height_y': extents[1],
        'height_z': extents[2],
    }


def fixture_compass_markers() -> Model:
    """Asymmetric 4-marker synthetic Model in x-east, y-north, z-up.

    Each cardinal marker has distinct height and footprint so mirroring,
    90/180-degree rotation, and Y-up vs Z-up swaps are immediately detectable:
      - west_tall    (-X): 8x8 m, 24 m tall
      - east_low     (+X): 8x8 m,  6 m tall
      - north_marker (+Y): 6x8 m, 12 m tall
      - south_street (-Y): 12x4 m, 3 m tall
    Global extents in metres: dx=32.0 ([-16, 16]), dy=34.0 ([-16, 18]), dz=24.0 ([0, 24]).
    """
    floors = (
        Floor('west_tall', ((-16.0, -4.0), (-8.0, -4.0), (-8.0, 4.0), (-16.0, 4.0)), 0.0, 24.0, 0.0),
        Floor('east_low', ((8.0, -4.0), (16.0, -4.0), (16.0, 4.0), (8.0, 4.0)), 0.0, 6.0, 0.0),
        Floor('north_marker', ((-3.0, 10.0), (3.0, 10.0), (3.0, 18.0), (-3.0, 18.0)), 0.0, 12.0, 0.0),
        Floor('south_street', ((-6.0, -16.0), (6.0, -16.0), (6.0, -12.0), (-6.0, -12.0)), 0.0, 3.0, 0.0),
    )
    return Model(floors=floors, site_area_m2=1600.0)


def fixture_synthetic_g9() -> Model:
    """Synthetic G+9 massing model: 4 m ground + 9 x 3 m upper floors = 31 m total height.

    Global extents in metres: dx=20.0 ([0, 20]), dy=10.0 ([0, 10]), dz=31.0 ([0, 31]).
    """
    outline = ((0.0, 0.0), (20.0, 0.0), (20.0, 10.0), (0.0, 10.0))
    floors = [Floor('G', outline, 0.0, 4.0, 20.0)]
    floors.extend(Floor(f'L{i}', outline, 4.0 + (i - 1) * 3.0, 3.0, 20.0) for i in range(1, 10))
    return Model(floors=tuple(floors), site_area_m2=1000.0)

"""Offline unit tests for aiyo_all_countries_shared.massing_3d.verify (pure-stdlib PNG/GLB verifiers and fixtures)."""

import json
from pathlib import Path
import struct
import subprocess
import sys
import unittest
import zlib


from aiyo_all_countries_shared.massing_3d.contract import make_request, validate_request
from aiyo_all_countries_shared.massing_3d.domain import calculate
from aiyo_all_countries_shared.massing_3d.verify import (
    fixture_compass_markers,
    fixture_synthetic_g9,
    verify_glb,
    verify_png,
)


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack('>I4s', len(data), chunk_type) + data + struct.pack('>I', crc)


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


def _encode_scanline(row: bytes, prev: bytes, bpp: int, filter_type: int) -> bytes:
    out = bytearray(len(row) + 1)
    out[0] = filter_type
    for i, val in enumerate(row):
        a = row[i - bpp] if i >= bpp else 0
        b = prev[i]
        c = prev[i - bpp] if i >= bpp else 0
        if filter_type == 0:
            encoded = val
        elif filter_type == 1:
            encoded = (val - a) & 0xFF
        elif filter_type == 2:
            encoded = (val - b) & 0xFF
        elif filter_type == 3:
            encoded = (val - ((a + b) >> 1)) & 0xFF
        elif filter_type == 4:
            encoded = (val - _paeth(a, b, c)) & 0xFF
        else:
            raise ValueError(filter_type)
        out[i + 1] = encoded
    return bytes(out)


def _make_png(width: int, height: int, rows: list[bytes], *, color_type: int = 2,
              filter_types: list[int] | None = None) -> bytes:
    bpp = 3 if color_type == 2 else 4
    filters = filter_types if filter_types is not None else [0] * height
    raw_parts = []
    prev = bytes(width * bpp)
    for row, flt in zip(rows, filters):
        raw_parts.append(_encode_scanline(row, prev, bpp, flt))
        prev = row
    ihdr = struct.pack('>IIBBBBB', width, height, 8, color_type, 0, 0, 0)
    idat = zlib.compress(b''.join(raw_parts))
    return (
        b'\x89PNG\r\n\x1a\n'
        + _png_chunk(b'IHDR', ihdr)
        + _png_chunk(b'IDAT', idat)
        + _png_chunk(b'IEND', b'')
    )


def _make_glb(doc: dict, bin_data: bytes | None = None) -> bytes:
    json_bytes = json.dumps(doc, separators=(',', ':')).encode('utf-8')
    json_pad = (4 - (len(json_bytes) % 4)) % 4
    json_bytes += b' ' * json_pad
    chunks = struct.pack('<II', len(json_bytes), 0x4E4F534A) + json_bytes
    if bin_data is not None:
        bin_pad = (4 - (len(bin_data) % 4)) % 4
        bin_padded = bin_data + b'\x00' * bin_pad
        chunks += struct.pack('<II', len(bin_padded), 0x004E4942) + bin_padded
    total_len = 12 + len(chunks)
    return struct.pack('<4sII', b'glTF', 2, total_len) + chunks


class VerifyPngTests(unittest.TestCase):
    def test_rgb_and_rgba_quadrants_across_all_five_filters(self):
        red = (255, 0, 0)
        blue = (0, 0, 255)
        green = (0, 255, 0)
        yellow = (255, 255, 0)

        for color_type in (2, 6):
            for filter_types in ([0, 1, 2, 3], [4, 2, 1, 4]):
                rows = []
                for y in range(4):
                    line = bytearray()
                    for x in range(4):
                        if y < 2 and x < 2:
                            px = red
                        elif y < 2:
                            px = blue
                        elif x < 2:
                            px = green
                        else:
                            px = yellow
                        line.extend(px)
                        if color_type == 6:
                            line.append(255)
                    rows.append(bytes(line))

                png = _make_png(4, 4, rows, color_type=color_type, filter_types=filter_types)
                info = verify_png(png)
                self.assertEqual(info['width'], 4)
                self.assertEqual(info['height'], 4)
                self.assertEqual(info['bit_depth'], 8)
                self.assertEqual(info['color_type'], color_type)
                self.assertTrue(info['non_monochrome'])
                self.assertEqual(info['quadrant_colors'], {
                    'top_left': [255.0, 0.0, 0.0],
                    'top_right': [0.0, 0.0, 255.0],
                    'bottom_left': [0.0, 255.0, 0.0],
                    'bottom_right': [255.0, 255.0, 0.0],
                })
                self.assertEqual(info['marker_colors'], {
                    'red': True, 'blue': True, 'green': True, 'yellow': True,
                })
                self.assertEqual(info['quadrant_markers'], {
                    'top_left': ['red'],
                    'top_right': ['blue'],
                    'bottom_left': ['green'],
                    'bottom_right': ['yellow'],
                })

    def test_monochrome_image_detected(self):
        rows = [bytes([128, 128, 128] * 4) for _ in range(4)]
        png = _make_png(4, 4, rows, color_type=2, filter_types=[0, 1, 2, 4])
        info = verify_png(png)
        self.assertFalse(info['non_monochrome'])
        self.assertEqual(info['quadrant_colors']['top_left'], [128.0, 128.0, 128.0])
        self.assertEqual(info['marker_colors'], {
            'red': False, 'blue': False, 'green': False, 'yellow': False,
        })

    def test_rejects_corrupt_truncated_and_non_png(self):
        valid_rows = [bytes([10, 20, 30] * 2) for _ in range(2)]
        valid = _make_png(2, 2, valid_rows, color_type=2)

        bad_crc = bytearray(valid)
        bad_crc[29] ^= 0xFF

        ihdr_ok = struct.pack('>IIBBBBB', 2, 2, 8, 2, 0, 0, 0)
        corrupt_zlib = (
            b'\x89PNG\r\n\x1a\n'
            + _png_chunk(b'IHDR', ihdr_ok)
            + _png_chunk(b'IDAT', b'not-zlib')
            + _png_chunk(b'IEND', b'')
        )
        missing_idat = (
            b'\x89PNG\r\n\x1a\n'
            + _png_chunk(b'IHDR', ihdr_ok)
            + _png_chunk(b'IEND', b'')
        )
        bad_filter = (
            b'\x89PNG\r\n\x1a\n'
            + _png_chunk(b'IHDR', ihdr_ok)
            + _png_chunk(b'IDAT', zlib.compress(bytes([9] + [0] * 6 + [0] + [0] * 6)))
            + _png_chunk(b'IEND', b'')
        )
        short_scanlines = (
            b'\x89PNG\r\n\x1a\n'
            + _png_chunk(b'IHDR', ihdr_ok)
            + _png_chunk(b'IDAT', zlib.compress(bytes([0] + [0] * 6)))
            + _png_chunk(b'IEND', b'')
        )
        zero_dim = (
            b'\x89PNG\r\n\x1a\n'
            + _png_chunk(b'IHDR', struct.pack('>IIBBBBB', 0, 2, 8, 2, 0, 0, 0))
            + _png_chunk(b'IDAT', zlib.compress(b''))
            + _png_chunk(b'IEND', b'')
        )

        cases = [
            b'',
            b'not a png file',
            valid[:20],
            valid[:-12],  # missing IEND
            bytes(bad_crc),
            corrupt_zlib,
            missing_idat,
            bad_filter,
            short_scanlines,
            zero_dim,
        ]
        for payload in cases:
            with self.subTest(size=len(payload)), self.assertRaises(ValueError):
                verify_png(payload)

        with self.assertRaises(ValueError):
            verify_png('not-bytes')  # type: ignore[arg-type]


class VerifyGlbTests(unittest.TestCase):
    def test_valid_minimal_glb_bounds(self):
        doc = {
            'asset': {'version': '2.0'},
            'meshes': [{'primitives': [{'attributes': {'POSITION': 0}}]}],
            'accessors': [{
                'type': 'VEC3',
                'componentType': 5126,
                'count': 8,
                'min': [0.0, 0.0, 0.0],
                'max': [20.0, 10.0, 31.0],
            }],
        }
        info = verify_glb(_make_glb(doc))
        self.assertEqual(info['version'], 2)
        self.assertEqual(info['mesh_count'], 1)
        self.assertEqual(info['node_count'], 0)
        self.assertEqual(info['camera_count'], 0)
        self.assertEqual(info['bounds_min'], [0.0, 0.0, 0.0])
        self.assertEqual(info['bounds_max'], [20.0, 10.0, 31.0])
        self.assertEqual(info['extents'], [20.0, 10.0, 31.0])
        self.assertEqual(info['height_y'], 10.0)
        self.assertEqual(info['height_z'], 31.0)

    def test_glb_with_node_transforms_cameras_and_bin_chunk(self):
        doc = {
            'asset': {'version': '2.0'},
            'buffers': [{'byteLength': 12}],
            'cameras': [{'type': 'perspective'}],
            'nodes': [
                {'children': [1], 'translation': [0.0, 4.0, 0.0]},
                {'mesh': 0, 'scale': [2.0, 1.0, 1.0]},
            ],
            'meshes': [{'primitives': [{'attributes': {'POSITION': 0}}]}],
            'accessors': [{
                'type': 'VEC3',
                'componentType': 5126,
                'count': 2,
                'min': [-5.0, 0.0, -3.0],
                'max': [5.0, 27.0, 7.0],
            }],
        }
        info = verify_glb(_make_glb(doc, bin_data=b'\x00' * 12))
        self.assertEqual(info['node_count'], 2)
        self.assertEqual(info['camera_count'], 1)
        self.assertEqual(info['bounds_min'], [-10.0, 4.0, -3.0])
        self.assertEqual(info['bounds_max'], [10.0, 31.0, 7.0])
        self.assertEqual(info['extents'], [20.0, 27.0, 10.0])
        self.assertEqual(info['height_y'], 27.0)
        self.assertEqual(info['height_z'], 10.0)

    def test_rejects_invalid_empty_and_corrupt_glb(self):
        valid_doc = {
            'asset': {'version': '2.0'},
            'meshes': [{'primitives': [{'attributes': {'POSITION': 0}}]}],
            'accessors': [{'type': 'VEC3', 'min': [0, 0, 0], 'max': [1, 1, 1]}],
        }
        valid = _make_glb(valid_doc)

        bad_magic = b'NOPE' + valid[4:]
        bad_version = struct.pack('<4sII', b'glTF', 1, len(valid)) + valid[12:]
        truncated = valid[:-4]
        non_json_first = struct.pack('<4sIIII', b'glTF', 2, 24, 4, 0x004E4942) + b'\x00\x00\x00\x00'
        corrupt_json = struct.pack('<4sIIII', b'glTF', 2, 24, 4, 0x4E4F534A) + b'{bad'

        bad_docs = [
            {'asset': {'version': '2.0'}, 'meshes': [], 'accessors': [{'type': 'VEC3', 'min': [0, 0, 0], 'max': [1, 1, 1]}]},
            {'asset': {'version': '2.0'}, 'meshes': [{'primitives': [{'attributes': {'POSITION': 0}}]}], 'accessors': []},
            {'asset': {'version': '2.0'}, 'meshes': [{'primitives': [{'attributes': {'POSITION': 0}}]}], 'accessors': [{'type': 'SCALAR', 'min': [0], 'max': [1]}]},
            {'asset': {'version': '2.0'}, 'meshes': [{'primitives': [{'attributes': {'POSITION': 0}}]}], 'accessors': [{'type': 'VEC3', 'min': [2, 0, 0], 'max': [1, 1, 1]}]},
            {'asset': {'version': '2.0'}, 'buffers': [{'byteLength': 16}], 'meshes': [{'primitives': [{'attributes': {'POSITION': 0}}]}], 'accessors': [{'type': 'VEC3', 'min': [0, 0, 0], 'max': [1, 1, 1]}]},
        ]

        cases = [b'', b'short', bad_magic, bad_version, truncated, non_json_first, corrupt_json]
        cases.extend(_make_glb(d) for d in bad_docs)
        for payload in cases:
            with self.subTest(size=len(payload)), self.assertRaises(ValueError):
                verify_glb(payload)


class FixtureTests(unittest.TestCase):
    def test_compass_markers_fixture_valid_and_asymmetric(self):
        model = fixture_compass_markers()
        calcs = calculate(model)
        req = make_request(model, 'job-compass', 'compass-markers')
        validate_request(req)

        self.assertEqual(calcs.levels, 4)
        self.assertEqual(calcs.height_m, 24.0)
        by_id = {f.id: f for f in model.floors}
        self.assertEqual(set(by_id), {'west_tall', 'east_low', 'north_marker', 'south_street'})
        self.assertTrue(all(x < 0 for x, _ in by_id['west_tall'].outline_m))
        self.assertTrue(all(x > 0 for x, _ in by_id['east_low'].outline_m))
        self.assertTrue(all(y > 0 for _, y in by_id['north_marker'].outline_m))
        self.assertTrue(all(y < 0 for _, y in by_id['south_street'].outline_m))
        self.assertGreater(by_id['west_tall'].height_m, by_id['north_marker'].height_m)
        self.assertGreater(by_id['north_marker'].height_m, by_id['east_low'].height_m)
        self.assertGreater(by_id['east_low'].height_m, by_id['south_street'].height_m)

        xs = [x for f in model.floors for x, _ in f.outline_m]
        ys = [y for f in model.floors for _, y in f.outline_m]
        dx, dy, dz = max(xs) - min(xs), max(ys) - min(ys), calcs.height_m
        self.assertEqual((dx, dy, dz), (32.0, 34.0, 24.0))

    def test_synthetic_g9_fixture_valid_and_exact_31m(self):
        model = fixture_synthetic_g9()
        calcs = calculate(model)
        req = make_request(model, 'job-g9', 'synthetic-g9')
        validate_request(req)

        self.assertEqual(calcs.levels, 10)
        self.assertEqual(calcs.height_m, 31.0)
        self.assertEqual(calcs.envelope_area_m2, 2000.0)
        self.assertEqual(calcs.assumed_gfa_m2, 1800.0)
        self.assertEqual(calcs.assumed_fsr, 1.8)
        self.assertEqual(model.floors[0].id, 'G')
        self.assertEqual((model.floors[0].elevation_m, model.floors[0].height_m), (0.0, 4.0))
        self.assertEqual(model.floors[-1].id, 'L9')
        self.assertEqual(model.floors[-1].elevation_m + model.floors[-1].height_m, 31.0)

    def test_verify_module_imports_pure_stdlib_without_site_packages(self):
        src = str(Path(__file__).resolve().parents[1] / 'src')
        script = (
            'import sys; sys.path.insert(0, sys.argv[1]); '
            'from aiyo_all_countries_shared.massing_3d.verify import verify_png, verify_glb, fixture_compass_markers, fixture_synthetic_g9; '
            'from aiyo_all_countries_shared.massing_3d.domain import calculate; '
            'assert calculate(fixture_synthetic_g9()).height_m == 31.0; '
            'assert calculate(fixture_compass_markers()).levels == 4'
        )
        subprocess.run([sys.executable, '-I', '-S', '-B', '-c', script, src], check=True)


if __name__ == '__main__':
    unittest.main()

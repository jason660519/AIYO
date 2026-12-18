"""Pure-Python 2D polygon overlap analysis for NSW cadastral and planning layers.

Computes exact polygon intersection area in local projected metres without
third-party geometry libraries (Ports & Adapters compliant). Never discards intersecting
features: boundary touches (<1% parcel coverage) and split controls are both
preserved with explicit area metrics for human review.
"""
from __future__ import annotations

from collections.abc import Sequence
import math

METRES_PER_DEGREE_LAT = 111_320.0
EPSILON = 1e-12


def _clean_ring(ring: Sequence[Sequence[float]]) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for coord in ring:
        if not isinstance(coord, (list, tuple)) or len(coord) < 2:
            continue
        x, y = float(coord[0]), float(coord[1])
        if not (math.isfinite(x) and math.isfinite(y)):
            continue
        if not pts or abs(x - pts[-1][0]) > EPSILON or abs(y - pts[-1][1]) > EPSILON:
            pts.append((x, y))
    if len(pts) >= 2 and abs(pts[0][0] - pts[-1][0]) <= EPSILON and abs(pts[0][1] - pts[-1][1]) <= EPSILON:
        pts.pop()
    return pts


def _centroid(rings: Sequence[Sequence[Sequence[float]]]) -> tuple[float, float] | None:
    xs: list[float] = []
    ys: list[float] = []
    for ring in rings:
        for x, y in _clean_ring(ring):
            xs.append(x)
            ys.append(y)
    if len(xs) < 3:
        return None
    return sum(xs) / len(xs), sum(ys) / len(ys)


def project_rings(
    rings: Sequence[Sequence[Sequence[float]]],
    origin: tuple[float, float],
) -> list[list[tuple[float, float]]]:
    """Project WGS84 (lon, lat) rings to local tangent-plane metres around origin."""
    lon0, lat0 = origin
    cos_lat = math.cos(math.radians(lat0))
    projected: list[list[tuple[float, float]]] = []
    for ring in rings:
        pts = _clean_ring(ring)
        if len(pts) < 3:
            continue
        projected.append([
            ((lon - lon0) * cos_lat * METRES_PER_DEGREE_LAT, (lat - lat0) * METRES_PER_DEGREE_LAT)
            for lon, lat in pts
        ])
    return projected


def signed_area(ring: Sequence[tuple[float, float]]) -> float:
    n = len(ring)
    if n < 3:
        return 0.0
    total = 0.0
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        total += x1 * y2 - x2 * y1
    return 0.5 * total


def _cross(o: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _point_in_triangle(
    p: tuple[float, float],
    a: tuple[float, float],
    b: tuple[float, float],
    c: tuple[float, float],
) -> bool:
    c1 = _cross(a, b, p)
    c2 = _cross(b, c, p)
    c3 = _cross(c, a, p)
    return c1 >= -EPSILON and c2 >= -EPSILON and c3 >= -EPSILON


def triangulate(ring: Sequence[tuple[float, float]]) -> list[tuple[tuple[float, float], tuple[float, float], tuple[float, float]]]:
    """Ear-clip a simple polygon (convex or concave) into CCW triangles."""
    area = signed_area(ring)
    if abs(area) <= EPSILON:
        return []
    verts = list(ring) if area > 0 else list(reversed(ring))
    # Strip collinear vertices before ear clipping.
    pruned: list[tuple[float, float]] = []
    n = len(verts)
    for i in range(n):
        prev_v, curr_v, next_v = verts[i - 1], verts[i], verts[(i + 1) % n]
        if abs(_cross(prev_v, curr_v, next_v)) > EPSILON:
            pruned.append(curr_v)
    verts = pruned
    if len(verts) < 3:
        return []

    triangles: list[tuple[tuple[float, float], tuple[float, float], tuple[float, float]]] = []
    guard = len(verts) * len(verts) + 10
    while len(verts) > 3 and guard > 0:
        guard -= 1
        ear_found = False
        m = len(verts)
        for i in range(m):
            a = verts[i - 1]
            b = verts[i]
            c = verts[(i + 1) % m]
            if _cross(a, b, c) <= EPSILON:
                continue
            if any(
                _point_in_triangle(verts[j], a, b, c)
                for j in range(m)
                if j not in ((i - 1) % m, i, (i + 1) % m)
            ):
                continue
            triangles.append((a, b, c))
            verts.pop(i)
            ear_found = True
            break
        if not ear_found:
            break
    if len(verts) == 3 and _cross(verts[0], verts[1], verts[2]) > EPSILON:
        triangles.append((verts[0], verts[1], verts[2]))
    return triangles


def _bbox(tri: Sequence[tuple[float, float]]) -> tuple[float, float, float, float]:
    xs = [p[0] for p in tri]
    ys = [p[1] for p in tri]
    return min(xs), min(ys), max(xs), max(ys)


def _clip_half_plane(
    poly: list[tuple[float, float]],
    edge_a: tuple[float, float],
    edge_b: tuple[float, float],
) -> list[tuple[float, float]]:
    if not poly:
        return []
    out: list[tuple[float, float]] = []
    prev = poly[-1]
    prev_val = _cross(edge_a, edge_b, prev)
    for curr in poly:
        curr_val = _cross(edge_a, edge_b, curr)
        curr_in = curr_val >= -EPSILON
        prev_in = prev_val >= -EPSILON
        if curr_in != prev_in:
            denom = prev_val - curr_val
            if abs(denom) > EPSILON:
                t = prev_val / denom
                out.append((prev[0] + t * (curr[0] - prev[0]), prev[1] + t * (curr[1] - prev[1])))
        if curr_in:
            out.append(curr)
        prev, prev_val = curr, curr_val
    return out


def triangle_intersection_area(
    t1: tuple[tuple[float, float], tuple[float, float], tuple[float, float]],
    t2: tuple[tuple[float, float], tuple[float, float], tuple[float, float]],
) -> float:
    b1, b2 = _bbox(t1), _bbox(t2)
    if b1[2] <= b2[0] + EPSILON or b2[2] <= b1[0] + EPSILON or b1[3] <= b2[1] + EPSILON or b2[3] <= b1[1] + EPSILON:
        return 0.0
    poly = list(t1)
    for i in range(3):
        poly = _clip_half_plane(poly, t2[i], t2[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    return abs(signed_area(poly))


def _signed_rings(rings: Sequence[list[tuple[float, float]]]) -> list[tuple[int, list[tuple[float, float]]]]:
    areas = [(ring, signed_area(ring)) for ring in rings]
    areas = [(r, a) for r, a in areas if abs(a) > EPSILON]
    if not areas:
        return []
    if len(areas) == 1:
        return [(1, areas[0][0])]
    outer_sign = 1 if max(areas, key=lambda item: abs(item[1]))[1] > 0 else -1
    return [(1 if (a > 0) == (outer_sign > 0) else -1, r) for r, a in areas]


def _clip_to_bbox(
    ring: list[tuple[float, float]],
    min_x: float,
    min_y: float,
    max_x: float,
    max_y: float,
) -> list[tuple[float, float]]:
    """Clip a polygon ring to an axis-aligned bounding box (exact intersection)."""
    edges = (
        ((min_x, min_y), (max_x, min_y)),
        ((max_x, min_y), (max_x, max_y)),
        ((max_x, max_y), (min_x, max_y)),
        ((min_x, max_y), (min_x, min_y)),
    )
    poly = list(ring)
    for a, b in edges:
        poly = _clip_half_plane(poly, a, b)
        if len(poly) < 3:
            return []
    return poly


def polygon_overlap(
    parcel_rings: Sequence[Sequence[Sequence[float]]],
    feature_rings: Sequence[Sequence[Sequence[float]]],
) -> dict | None:
    """Compute exact overlap area and parcel coverage ratio between two WGS84 polygons."""
    origin = _centroid(parcel_rings)
    if origin is None:
        return None
    p_signed = _signed_rings(project_rings(parcel_rings, origin))
    f_signed = _signed_rings(project_rings(feature_rings, origin))
    if not p_signed or not f_signed:
        return None
    parcel_area = sum(sign * abs(signed_area(r)) for sign, r in p_signed)
    if parcel_area <= EPSILON:
        return None

    p_xs = [pt[0] for _, r in p_signed for pt in r]
    p_ys = [pt[1] for _, r in p_signed for pt in r]
    p_min_x, p_min_y, p_max_x, p_max_y = min(p_xs), min(p_ys), max(p_xs), max(p_ys)

    p_tris = [(sign, triangulate(r)) for sign, r in p_signed]
    if not any(tris for _, tris in p_tris):
        return None

    # Pre-clip large EPI feature rings to the parcel bounding box before triangulation:
    # P ∩ F == P ∩ (F ∩ BBox(P)), preserving exact area while avoiding O(n^2) ear clipping
    # over distant council-wide polygon vertices.
    f_tris: list[tuple[int, list[tuple[tuple[float, float], tuple[float, float], tuple[float, float]]]]] = []
    any_valid_feature = False
    for sign, ring in f_signed:
        rx = [pt[0] for pt in ring]
        ry = [pt[1] for pt in ring]
        if max(rx) <= p_min_x + EPSILON or min(rx) >= p_max_x - EPSILON or max(ry) <= p_min_y + EPSILON or min(ry) >= p_max_y - EPSILON:
            any_valid_feature = True
            continue
        clipped = _clip_to_bbox(ring, p_min_x, p_min_y, p_max_x, p_max_y)
        any_valid_feature = True
        if len(clipped) >= 3 and abs(signed_area(clipped)) > EPSILON:
            tris = triangulate(clipped)
            if tris:
                f_tris.append((sign, tris))
    if not any_valid_feature:
        return None

    overlap = 0.0
    for sign_p, tris_p in p_tris:
        for sign_f, tris_f in f_tris:
            ring_overlap = 0.0
            for tp in tris_p:
                for tf in tris_f:
                    ring_overlap += triangle_intersection_area(tp, tf)
            overlap += sign_p * sign_f * ring_overlap

    overlap = max(0.0, min(parcel_area, overlap))
    ratio = overlap / parcel_area
    return dict(
        parcel_area_m2=round(parcel_area, 2),
        overlap_area_m2=round(overlap, 2),
        coverage_ratio=round(ratio, 6),
    )


def classify_layer_overlaps(
    parcel_rings: Sequence[Sequence[Sequence[float]]] | None,
    features: Sequence[dict],
    *,
    boundary_threshold: float = 0.01,
    full_threshold: float = 0.99,
) -> tuple[str, list[dict]]:
    """Attach overlap metrics to intersecting features and classify layer status.

    Never drops intersecting features. Returns `(status, annotated_rows)`.
    """
    if not features:
        return 'no_result', []
    annotated: list[dict] = []
    all_measured = bool(parcel_rings)
    for feature in features:
        attrs = dict(feature.get('attributes') or {})
        rings = (feature.get('geometry') or {}).get('rings') if isinstance(feature.get('geometry'), dict) else None
        metrics = polygon_overlap(parcel_rings, rings) if (parcel_rings and rings) else None
        if metrics is None:
            all_measured = False
            annotated.append(attrs)
        else:
            ratio = metrics['coverage_ratio']
            relation = (
                'boundary_touch' if ratio < boundary_threshold
                else 'full_coverage' if ratio >= full_threshold
                else 'partial_overlap'
            )
            annotated.append({**attrs, 'overlap': {**metrics, 'relation': relation}})

    if len(annotated) == 1:
        if all_measured and annotated[0]['overlap']['relation'] == 'boundary_touch':
            return 'boundary_touch_only', annotated
        return 'candidate', annotated

    if not all_measured:
        return 'multiple', annotated

    material = [row for row in annotated if row['overlap']['relation'] != 'boundary_touch']
    if len(material) == 0:
        return 'boundary_touch_only', annotated
    if len(material) == 1:
        return 'candidate_with_boundary_touch', annotated
    return 'split_control', annotated

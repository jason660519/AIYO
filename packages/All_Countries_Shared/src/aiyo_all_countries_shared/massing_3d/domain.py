from dataclasses import asdict, dataclass
import hashlib
import json
import math


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def finite(value, label):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f'{label} must be finite')


def polygon_area(points):
    if len(points) < 3 or len(set(points)) != len(points):
        raise ValueError('outline must contain distinct vertices')
    for point in points:
        if len(point) != 2:
            raise ValueError('outline must use XY pairs')
        for value in point:
            finite(value, 'coordinate')
    # Restrict v1 to convex rings so invalid/self-crossing footprints cannot inflate areas.
    turns = []
    for a, b, c in zip(points, points[1:] + points[:1], points[2:] + points[:2]):
        turns.append((b[0]-a[0])*(c[1]-b[1]) - (b[1]-a[1])*(c[0]-b[0]))
    if not (all(t > 0 for t in turns) or all(t < 0 for t in turns)):
        raise ValueError('outline must be a strictly convex ordered ring')
    # Check each edge against every other vertex, including star-shaped rings.
    for a, b in zip(points, points[1:] + points[:1]):
        sides = [(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
                 for p in points if p != a and p != b]
        if not (all(s > 0 for s in sides) or all(s < 0 for s in sides)):
            raise ValueError('outline must not self-intersect')
    area = abs(sum(a[0]*b[1]-b[0]*a[1]
                   for a, b in zip(points, points[1:] + points[:1]))) / 2
    finite(area, 'polygon area')
    if area <= 0:
        raise ValueError('outline area must be positive')
    return area


@dataclass(frozen=True)
class Floor:
    id: str
    outline_m: tuple[tuple[float, float], ...]
    elevation_m: float
    height_m: float
    gfa_deduction_m2: float


@dataclass(frozen=True)
class Model:
    floors: tuple[Floor, ...]
    site_area_m2: float


@dataclass(frozen=True)
class Calculations:
    levels: int
    height_m: float
    envelope_area_m2: float
    assumed_gfa_m2: float
    assumed_fsr: float
    input_hash: str


def calculate(model: Model) -> Calculations:
    finite(model.site_area_m2, 'site area')
    if model.site_area_m2 <= 0 or not model.floors:
        raise ValueError('positive site area and floors required')
    if len({f.id for f in model.floors}) != len(model.floors):
        raise ValueError('duplicate floor IDs')
    areas, gfa = [], []
    for floor in model.floors:
        for value in (floor.elevation_m, floor.height_m, floor.gfa_deduction_m2):
            finite(value, 'floor value')
        area = polygon_area(floor.outline_m)
        if floor.height_m <= 0 or not 0 <= floor.gfa_deduction_m2 <= area:
            raise ValueError('invalid floor height or GFA deduction')
        areas.append(area)
        gfa.append(area-floor.gfa_deduction_m2)
    height = max(f.elevation_m+f.height_m for f in model.floors) - min(f.elevation_m for f in model.floors)
    for value in (height, sum(areas), sum(gfa), sum(gfa)/model.site_area_m2):
        finite(value, 'calculation result')
    return Calculations(len(model.floors), height, sum(areas), sum(gfa),
                        sum(gfa)/model.site_area_m2, digest(asdict(model)))

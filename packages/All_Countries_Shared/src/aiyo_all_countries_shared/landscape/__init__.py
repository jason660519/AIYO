"""Country-neutral landscape layout: soil classification, zones and plant placement on a lot.

Geometry is in lot-local metres. Jurisdiction rules (deep-soil %, minimum dimensions, tree counts)
live in the state packages and are passed in, so this module never hard-codes a planning control.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMA = Path(__file__).parent / "schemas" / "landscape.schema.json"
CELL = 0.25

# Soil per tree size follows the NSW Apartment Design Guide Part 4P table; the forms themselves are generic.
PLANT_FORMS: dict[str, dict] = {
    "tree_large": {"category": "tree", "height_m": 13.0, "crown_d_m": 10.0, "soil_depth_m": 1.2, "soil_side_m": 10.0},
    "tree_medium": {"category": "tree", "height_m": 9.0, "crown_d_m": 7.0, "soil_depth_m": 1.0, "soil_side_m": 6.0},
    "tree_small": {"category": "tree", "height_m": 6.0, "crown_d_m": 4.0, "soil_depth_m": 0.8, "soil_side_m": 3.5},
    "shrub": {"category": "shrub", "height_m": 1.4, "crown_d_m": 1.2, "soil_depth_m": 0.6, "soil_side_m": 1.0},
}
TREE_ORDER = ("tree_large", "tree_medium", "tree_small")

ZONE_KINDS = ("deep_soil", "planting_strip", "planter_on_slab", "hardscape", "driveway")


@dataclass
class Rect:
    x: float
    y: float
    w: float
    d: float
    kind: str = ""

    def contains(self, px: float, py: float) -> bool:
        return self.x <= px < self.x + self.w and self.y <= py < self.y + self.d


@dataclass
class LayoutInput:
    lot: list[list[float]]
    building: Rect
    structure_below: list[Rect] = field(default_factory=list)  # basements, tanks: no deep soil above
    hardscape: list[Rect] = field(default_factory=list)  # driveways, paths, bins
    deep_soil_min_dim_m: float = 3.0
    tree_clearance_m: float = 1.0  # trunk to building wall


def _in_poly(px: float, py: float, pts: list) -> bool:
    inside = False
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


class _Grid:
    def __init__(self, lot: list) -> None:
        xs, ys = [p[0] for p in lot], [p[1] for p in lot]
        self.x0, self.y0 = min(xs), min(ys)
        self.nx = int(math.ceil((max(xs) - self.x0) / CELL))
        self.ny = int(math.ceil((max(ys) - self.y0) / CELL))
        self.label = [[None] * self.nx for _ in range(self.ny)]
        for j in range(self.ny):
            for i in range(self.nx):
                if _in_poly(*self.centre(i, j), lot):
                    self.label[j][i] = "soil"

    def centre(self, i: int, j: int) -> tuple[float, float]:
        return self.x0 + (i + 0.5) * CELL, self.y0 + (j + 0.5) * CELL

    def paint(self, r: Rect, kind: str, only: tuple = ("soil",)) -> None:
        i0, i1 = max(0, int((r.x - self.x0) / CELL)), min(self.nx, int(math.ceil((r.x + r.w - self.x0) / CELL)))
        j0, j1 = max(0, int((r.y - self.y0) / CELL)), min(self.ny, int(math.ceil((r.y + r.d - self.y0) / CELL)))
        for j in range(j0, j1):
            for i in range(i0, i1):
                if self.label[j][i] in only and r.contains(*self.centre(i, j)):
                    self.label[j][i] = kind

    def anchors(self, kind: str, size_m: float) -> list[tuple[float, float]]:
        """Centres of every size x size square made only of `kind`."""
        k = max(1, int(round(size_m / CELL)))
        ok = [[self.label[j][i] == kind for i in range(self.nx)] for j in range(self.ny)]
        run = [[0] * (self.nx + 1) for _ in range(self.ny + 1)]
        for j in range(self.ny):
            for i in range(self.nx):
                run[j + 1][i + 1] = ok[j][i] + run[j][i + 1] + run[j + 1][i] - run[j][i]
        return [
            (self.x0 + (i + k / 2) * CELL, self.y0 + (j + k / 2) * CELL)
            for j in range(self.ny - k + 1)
            for i in range(self.nx - k + 1)
            if run[j + k][i + k] - run[j][i + k] - run[j + k][i] + run[j][i] == k * k
        ]

    def fits(self, kind: str, size_m: float) -> list[list[bool]]:
        """Morphological opening: cells covered by some size x size square made only of `kind`."""
        k = max(1, int(round(size_m / CELL)))
        ok = [[self.label[j][i] == kind for i in range(self.nx)] for j in range(self.ny)]
        run = [[0] * (self.nx + 1) for _ in range(self.ny + 1)]
        for j in range(self.ny):
            for i in range(self.nx):
                run[j + 1][i + 1] = ok[j][i] + run[j][i + 1] + run[j + 1][i] - run[j][i]
        anchor = [[False] * self.nx for _ in range(self.ny)]
        for j in range(self.ny - k + 1):
            for i in range(self.nx - k + 1):
                if run[j + k][i + k] - run[j][i + k] - run[j + k][i] + run[j][i] == k * k:
                    anchor[j][i] = True
        covered = [[False] * self.nx for _ in range(self.ny)]
        for j in range(self.ny):
            for i in range(self.nx):
                if anchor[j][i]:
                    for jj in range(j, j + k):
                        for ii in range(i, i + k):
                            covered[jj][ii] = True
        return covered

    def rects(self, kind: str) -> list[list[float]]:
        """Merge row runs of one label into rectangles [x, y, w, d] for drawing."""
        out, open_runs = [], {}
        for j in range(self.ny + 1):
            runs, i = {}, 0
            while j < self.ny and i < self.nx:
                if self.label[j][i] == kind:
                    s = i
                    while i < self.nx and self.label[j][i] == kind:
                        i += 1
                    runs[(s, i)] = j
                else:
                    i += 1
            for key, start in list(open_runs.items()):
                if key not in runs:
                    s, e = key
                    out.append([round(self.x0 + s * CELL, 3), round(self.y0 + start * CELL, 3), round((e - s) * CELL, 3), round((j - start) * CELL, 3)])
                    del open_runs[key]
            for key in runs:
                open_runs.setdefault(key, j)
        return out

    def area(self, kind: str) -> float:
        return sum(row.count(kind) for row in self.label) * CELL * CELL


def _wall_distance(px: float, py: float, b: Rect) -> float:
    dx = max(b.x - px, 0.0, px - (b.x + b.w))
    dy = max(b.y - py, 0.0, py - (b.y + b.d))
    return math.hypot(dx, dy)


def auto_layout(inp: LayoutInput) -> dict:
    """Classify the lot into soil zones, then place the largest trees deep soil can feed, then shrubs."""
    g = _Grid(inp.lot)
    g.paint(inp.building, "building")
    for r in inp.hardscape:
        g.paint(r, "driveway" if r.kind == "driveway" else "hardscape")
    for r in inp.structure_below:
        g.paint(r, "planter_on_slab")
    deep = g.fits("soil", inp.deep_soil_min_dim_m)
    for j in range(g.ny):
        for i in range(g.nx):
            if g.label[j][i] == "soil":
                g.label[j][i] = "deep_soil" if deep[j][i] else "planting_strip"

    plants: list[dict] = []
    taken: list[tuple[float, float, float]] = []
    for form in TREE_ORDER:
        spec = PLANT_FORMS[form]
        r = spec["crown_d_m"] / 2
        candidates = [
            (_wall_distance(px, py, inp.building), px, py)
            for px, py in g.anchors("deep_soil", spec["soil_side_m"])
            if _wall_distance(px, py, inp.building) >= max(inp.tree_clearance_m, r * 0.5)
        ]
        candidates.sort(key=lambda c: (-round(c[0], 1), c[2], c[1]))
        for _, px, py in candidates:
            # Each tree needs its own soil square, so trunks sit at least one soil side apart and crowns do not merge.
            if all(math.hypot(px - qx, py - qy) >= max(spec["soil_side_m"], r + qr) for qx, qy, qr in taken):
                taken.append((px, py, r))
                plants.append({"id": f"LT{len(plants) + 1:02d}", "form": form, "local": [round(px, 2), round(py, 2)], **spec})

    shrub = PLANT_FORMS["shrub"]
    for kind in ("planting_strip", "planter_on_slab"):
        step = int(round(1.6 / CELL))
        for j in range(0, g.ny, step):
            for i in range(0, g.nx, step):
                if g.label[j][i] != kind:
                    continue
                px, py = g.centre(i, j)
                if any(math.hypot(px - qx, py - qy) < qr for qx, qy, qr in taken):
                    continue
                plants.append({"id": f"LS{len(plants) + 1:02d}", "form": "shrub", "local": [round(px, 2), round(py, 2)], **shrub})

    zones = [{"kind": k, "area_m2": round(g.area(k), 1), "rects": g.rects(k)} for k in ZONE_KINDS if g.area(k) > 0]
    return {
        "zones": zones,
        "plants": plants,
        "site_area_m2": round(sum(g.area(k) for k in (*ZONE_KINDS, "building")), 1),
        "deep_soil_min_dim_m": inp.deep_soil_min_dim_m,
        "method": f"{CELL} m grid; deep soil = soil not over structure that fits a {inp.deep_soil_min_dim_m} m square; "
        "trees largest-first where their soil square fits, farthest from the building.",
    }


def validate_landscape(payload: dict) -> None:
    Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8"))).validate(payload)

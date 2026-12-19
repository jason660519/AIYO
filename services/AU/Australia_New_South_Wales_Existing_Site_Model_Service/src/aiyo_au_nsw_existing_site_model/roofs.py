"""Roof massing from a point-cloud height raster, in the lot frame (standard library only).

Splits a neighbour into a main body (heights >= main_min_m) with a hip or gable
roof, and lower attached parts (balcony stacks, porches, garages).
"""

from __future__ import annotations

import math
import statistics
from typing import Callable

STEP = 0.25


def _pct(vals: list[float], q: float) -> float:
    vals = sorted(vals)
    return vals[min(len(vals) - 1, max(0, int(q / 100 * (len(vals) - 1))))]


def _components(mask: dict[tuple[int, int], float]) -> list[list[tuple[int, int]]]:
    seen, out = set(), []
    for start in mask:
        if start in seen:
            continue
        stack, comp = [start], []
        seen.add(start)
        while stack:
            i, j = stack.pop()
            comp.append((i, j))
            for nb in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if nb in mask and nb not in seen:
                    seen.add(nb)
                    stack.append(nb)
        out.append(comp)
    return out


def analyse_roof(sample: Callable[[float, float], float | None], roof_box: list[float], cfg: dict) -> dict:
    """sample(px, py) -> height above ground in metres (lot frame)."""
    x0, y0, x1, y1 = roof_box
    nx, ny = int((x1 - x0) / STEP) + 1, int((y1 - y0) / STEP) + 1
    grid: dict[tuple[int, int], float] = {}
    for i in range(nx):
        for j in range(ny):
            h = sample(x0 + i * STEP, y0 + j * STEP)
            if h is not None and h > 2.2:
                grid[(i, j)] = h
    main_min = float(cfg["main_min_m"])
    body = {k: h for k, h in grid.items() if h >= main_min}
    bi = [i for i, _ in body]
    bj = [j for _, j in body]
    bx0, bx1 = x0 + _pct(bi, 1) * STEP, x0 + _pct(bi, 99) * STEP
    by0, by1 = y0 + _pct(bj, 1) * STEP, y0 + _pct(bj, 99) * STEP
    heights = list(body.values())
    ridge = _pct(heights, 98)

    def inside(i: int, j: int, margin: float = 0.0) -> bool:
        x, y = x0 + i * STEP, y0 + j * STEP
        return bx0 + margin <= x <= bx1 - margin and by0 + margin <= y <= by1 - margin

    ring = [h for (i, j), h in body.items() if inside(i, j) and not inside(i, j, 0.6)]
    eave = statistics.median(ring) if ring else _pct(heights, 5)

    def profile(axis: str, near: tuple[str, float] | None = None) -> list[tuple[float, float]]:
        bins: dict[int, list[float]] = {}
        for (i, j), h in body.items():
            if not inside(i, j):
                continue
            if near and abs((x0 + i * STEP if near[0] == "x" else y0 + j * STEP) - near[1]) > 1.0:
                continue
            bins.setdefault(i if axis == "x" else j, []).append(h)
        start = x0 if axis == "x" else y0
        return sorted((start + k * STEP, statistics.mean(v)) for k, v in bins.items() if len(v) >= 3)

    px_, py_ = profile("x"), profile("y")
    rng = lambda p: max(v for _, v in p) - min(v for _, v in p)  # noqa: E731
    axis = "y" if rng(px_) >= rng(py_) else "x"
    cross, along = (px_, py_) if axis == "y" else (py_, px_)
    smooth = [(c, statistics.mean(v for c2, v in cross if abs(c2 - c) <= 1.0)) for c, _ in cross]
    ridge_pos = max(smooth, key=lambda cv: cv[1])[0]
    hip = (0.0, 0.0)
    if cfg.get("roof_form", "hip") != "gable":
        # Along the ridge line only, smoothed over 2 m so antennas and chimneys do not read as ridge;
        # each end gets its own hip run because real roofs are rarely symmetric.
        line = profile(axis, ("x" if axis == "y" else "y", ridge_pos)) or along
        line = [(c, statistics.mean(v for c2, v in line if abs(c2 - c) <= 1.0)) for c, _ in line]
        top = ridge - 0.5
        lo, hi = (by0, by1 + STEP) if axis == "y" else (bx0, bx1 + STEP)
        first = next((c for c, v in line if v >= top), lo)
        last = next((c for c, v in reversed(line) if v >= top), hi)
        hip = (round(max(0.0, first - lo), 2), round(max(0.0, hi - last), 2))
    half = max(ridge_pos - (bx0 if axis == "y" else by0), (bx1 if axis == "y" else by1) - ridge_pos)
    pitch = math.degrees(math.atan2(ridge - eave, max(half, 0.1)))

    def side(i: int, j: int) -> str:
        x, y = x0 + i * STEP, y0 + j * STEP
        if x < bx0:
            return "east"  # lot frame: x grows westward
        if x > bx1:
            return "west"
        return "north" if y < by0 else "south"

    low = {k: h for k, h in grid.items() if not inside(*k, -0.25)}
    by_side: dict[str, dict] = {}
    for k, h in low.items():
        by_side.setdefault(side(*k), {})[k] = h
    parts = []
    for face, cells in by_side.items():
        for comp in _components(cells):
            if len(comp) * STEP * STEP < 3.0:
                continue
            ci = [i for i, _ in comp]
            cj = [j for _, j in comp]
            parts.append(
                {
                    "box": [
                        round(x0 + min(ci) * STEP, 2),
                        round(y0 + min(cj) * STEP, 2),
                        round(x0 + max(ci) * STEP + STEP, 2),
                        round(y0 + max(cj) * STEP + STEP, 2),
                    ],
                    "height_m": round(statistics.median(cells[k] for k in comp), 2),
                    "kind": cfg.get("low_kind", "annex"),
                    "face": face,
                }
            )
    return {
        "body_roof_box": [round(bx0, 2), round(by0, 2), round(bx1 + STEP, 2), round(by1 + STEP, 2)],
        "eave_m": round(eave, 2),
        "ridge_m": round(ridge, 2),
        "ridge_axis": axis,
        "ridge_pos": round(ridge_pos, 2),
        "hip_inset_m": list(hip),
        "pitch_deg": round(pitch, 1),
        "roof_form": cfg.get("roof_form", "hip"),
        "storeys": int(cfg.get("storeys", 1)),
        "units": int(cfg.get("units", 1)),
        "wall_colour": cfg.get("wall_colour", "#b8a48e"),
        "low_parts": sorted(parts, key=lambda p: (p["box"][1], p["box"][0])),
        "method": f"Lot-frame raster at {STEP} m; body = heights >= {main_min} m; eave = median of the body edge ring",
    }

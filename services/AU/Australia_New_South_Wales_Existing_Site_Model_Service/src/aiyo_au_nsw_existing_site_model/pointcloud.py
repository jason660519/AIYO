"""Landmark extraction from unclassified WebODM point clouds (optional extra: pointcloud).

Ground -> height above ground -> colour split (vegetation vs built) -> components.
Thin poles are found by vertical point continuity, because photogrammetry rarely
reconstructs them as solid surfaces.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

CELL = 0.25


def _deps():
    try:
        import laspy
        import numpy as np
        from scipy import ndimage as nd
    except ImportError as exc:  # pragma: no cover - depends on the optional extra
        raise RuntimeError(
            "Point-cloud extraction needs the 'pointcloud' extra: "
            "uv run --package aiyo-au-nsw-existing-site-model --extra pointcloud aiyo-site-model build <study>"
        ) from exc
    return laspy, np, nd


@dataclass
class Cloud:
    x: object
    y: object
    z: object
    rgb: object


@dataclass
class Grid:
    e0: float
    n0: float
    radius: float
    dtm: object
    hag: object
    exg: object
    valid: object
    rgb: object = None

    @property
    def size(self) -> int:
        return self.dtm.shape[0]

    def cell_to_utm(self, r: float, c: float) -> tuple[float, float]:
        return self.e0 - self.radius + (c + 0.5) * CELL, self.n0 + self.radius - (r + 0.5) * CELL


def load_cloud(path: Path, e0: float, n0: float, radius: float) -> Cloud:
    laspy, np, _ = _deps()
    las = laspy.read(path)
    x, y, z = np.asarray(las.x), np.asarray(las.y), np.asarray(las.z)
    keep = (np.abs(x - e0) < radius - 0.01) & (np.abs(y - n0) < radius - 0.01)
    rgb = np.stack([np.asarray(las.red), np.asarray(las.green), np.asarray(las.blue)], 1)[keep].astype(float)
    if rgb.max() > 255:
        rgb /= 256.0
    return Cloud(x[keep], y[keep], z[keep], rgb)


def build_grid(cloud: Cloud, e0: float, n0: float, radius: float) -> Grid:
    _, np, nd = _deps()
    n = int(2 * radius / CELL)
    col = ((cloud.x - (e0 - radius)) / CELL).astype(int)
    row = (((n0 + radius) - cloud.y) / CELL).astype(int)
    idx = row * n + col
    zmin = np.full(n * n, np.inf)
    zmax = np.full(n * n, -np.inf)
    np.minimum.at(zmin, idx, cloud.z)
    np.maximum.at(zmax, idx, cloud.z)
    zmin, zmax = zmin.reshape(n, n), zmax.reshape(n, n)
    valid = np.isfinite(zmax)
    low = np.where(valid, zmin, np.nan)
    low = np.where(np.isnan(low), np.nanmedian(low), low)
    low = nd.median_filter(low, size=9)
    med = nd.median_filter(low, size=41)
    low = np.where(low < med - 1.5, med, low)  # sub-ground reconstruction noise
    g = nd.uniform_filter(nd.grey_opening(low, size=int(22 / CELL)), size=int(8 / CELL))
    ground = low - g < 0.6
    gs = nd.uniform_filter(np.where(ground, low, 0), size=int(6 / CELL))
    w = nd.uniform_filter(ground.astype(float), size=int(6 / CELL))
    dtm = np.where(w > 0.02, gs / np.maximum(w, 1e-6), g)
    hag = np.where(valid, zmax - dtm, 0.0)
    top = cloud.z >= zmax.ravel()[idx] - 0.3
    s = np.zeros((n * n, 3))
    c = np.zeros(n * n)
    np.add.at(s, idx[top], cloud.rgb[top])
    np.add.at(c, idx[top], 1)
    mc = (s / np.maximum(c, 1)[:, None]).reshape(n, n, 3)
    exg = (2 * mc[..., 1] - mc[..., 0] - mc[..., 2]) / np.maximum(mc.sum(2), 1)
    return Grid(e0, n0, radius, dtm, hag, exg, valid, mc)


def estimate_shift(a: Grid, b: Grid, search_m: float = 10.0) -> dict:
    """Planimetric (E, N) translation that moves dataset b onto a, plus ground dz."""
    _, np, _ = _deps()
    fa, fb = np.clip(a.hag, 0, 12), np.clip(b.hag, 0, 12)
    def search(rc: int, cc: int, span: int, stride: int, best: tuple) -> tuple:
        for dr in range(rc - span, rc + span + 1, stride):
            for dc in range(cc - span, cc + span + 1, stride):
                sb = np.roll(np.roll(fb, dr, 0), dc, 1)
                m = a.valid & np.roll(np.roll(b.valid, dr, 0), dc, 1)
                score = float(np.abs(fa - sb)[m].mean())
                if score < best[0]:
                    best = (score, dr, dc)
        return best

    coarse = search(0, 0, int(search_m / CELL), 2, (math.inf, 0, 0))
    score, dr, dc = search(coarse[1], coarse[2], 2, 1, coarse)
    m = a.valid & np.roll(np.roll(b.valid, dr, 0), dc, 1) & (a.hag < 0.3)
    dz = float(np.median((np.roll(np.roll(b.dtm, dr, 0), dc, 1) - a.dtm)[m]))
    return {"de_m": dc * CELL, "dn_m": -dr * CELL, "dz_m": round(dz, 2), "mean_abs_hag_diff_m": round(score, 2)}


def detect_buildings(g: Grid, min_area_m2: float = 25.0) -> list[dict]:
    _, np, nd = _deps()
    built = nd.binary_opening((g.hag > 2.0) & (g.exg <= 0.06), iterations=2)
    lab, _ = nd.label(built)
    out = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        m = lab[sl] == i
        area = float(m.sum()) * CELL * CELL
        if area < min_area_m2:
            continue
        rr, cc = np.nonzero(m)
        cells = [(r + sl[0].start, c + sl[1].start) for r, c in zip(rr[::12], cc[::12])]
        hs = g.hag[sl][m]
        item = {
            "cells_utm": [g.cell_to_utm(r, c) for r, c in cells],
            "area_m2": round(area, 1),
            "eave_m": round(float(np.percentile(hs, 15)), 2),
            "ridge_m": round(float(np.percentile(hs, 98)), 2),
        }
        if area >= 60:
            # Height raster (0.1 m) around the roof so the frame-dependent roof analysis can run without NumPy.
            pad = 8
            r0, c0 = max(sl[0].start - pad, 0), max(sl[1].start - pad, 0)
            r1, c1 = min(sl[0].stop + pad, g.size), min(sl[1].stop + pad, g.size)
            item["raster"] = {
                "r0": int(r0),
                "c0": int(c0),
                "cell_m": CELL,
                "origin_utm": [g.e0 - g.radius, g.n0 + g.radius],
                "hag": np.round(g.hag[r0:r1, c0:c1], 1).tolist(),
                # Roof cells of this component only; the padded window also holds overhanging canopy.
                "roof_mask": (lab[r0:r1, c0:c1] == i).astype(int).tolist(),
            }
            if g.rgb is not None:
                item["roof_rgb"] = [int(v) for v in np.median(g.rgb[sl][m], axis=0)]
        out.append(item)
    return out


def detect_trees(g: Grid, min_height_m: float = 3.0) -> list[dict]:
    _, np, nd = _deps()
    veg = (g.hag > 2.0) & (g.exg > 0.06)
    vh = np.where(veg, g.hag, 0.0)
    peaks = (nd.gaussian_filter(vh, 1.5) == nd.maximum_filter(nd.gaussian_filter(vh, 1.5), size=int(4 / CELL))) & (
        vh > min_height_m
    )
    lab, _ = nd.label(veg)
    areas = np.bincount(lab.ravel()) * CELL * CELL
    vmax = nd.maximum_filter(vh, size=5)
    cand = sorted(((float(vmax[r, c]), r, c) for r, c in zip(*np.nonzero(peaks))), reverse=True)
    accepted: list[tuple[float, float, float, float]] = []
    for h, r, c in cand:
        e, n = g.cell_to_utm(r, c)
        crown = min(7.0, max(1.5, 0.45 * h, math.sqrt(areas[lab[r, c]] / math.pi) if lab[r, c] else 1.5))
        if any(math.hypot(e - e2, n - n2) < max(3.0, 0.7 * max(cr, crown)) for e2, n2, _, cr in accepted):
            continue
        accepted.append((e, n, h, crown))
    return [{"utm": (e, n), "height_m": round(h, 1), "crown_r_m": round(cr, 1)} for e, n, h, cr in accepted]


def detect_poles(cloud: Cloud, g: Grid) -> list[dict]:
    _, np, nd = _deps()
    cell = 0.5
    n = int(2 * g.radius / cell)
    col = ((cloud.x - (g.e0 - g.radius)) / CELL).astype(int).clip(0, g.size - 1)
    row = (((g.n0 + g.radius) - cloud.y) / CELL).astype(int).clip(0, g.size - 1)
    h = cloud.z - g.dtm[row, col]
    exg = (2 * cloud.rgb[:, 1] - cloud.rgb[:, 0] - cloud.rgb[:, 2]) / np.maximum(cloud.rgb.sum(1), 1)
    c2 = ((cloud.x - (g.e0 - g.radius)) / cell).astype(int).clip(0, n - 1)
    r2 = (((g.n0 + g.radius) - cloud.y) / cell).astype(int).clip(0, n - 1)
    sel = (h > 0.75) & (h < 7.5) & (exg < 0.05)
    occ = np.zeros((n, n, 9), bool)
    occ[r2[sel], c2[sel], ((h[sel] - 0.75) / 0.75).astype(int)] = True
    score = nd.maximum_filter(occ, size=(3, 3, 1)).sum(2)
    mid = occ[..., 2:7].any(2).astype(float)
    ring = nd.uniform_filter(mid, size=11) * 121 - nd.uniform_filter(mid, size=5) * 25
    cand = (score >= 7) & (ring < 30)
    lab, _ = nd.label(nd.binary_dilation(cand, iterations=1))
    out = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        m = (lab[sl] == i) & cand[sl]
        rr, cc = np.nonzero(m)
        r, c = rr.mean() + sl[0].start, cc.mean() + sl[1].start
        e = g.e0 - g.radius + (c + 0.5) * cell
        nn = g.n0 + g.radius - (r + 0.5) * cell
        near = (np.abs(cloud.x - e) < 1) & (np.abs(cloud.y - nn) < 1)
        top = float(np.percentile(h[near], 99)) if near.any() else 0.0
        out.append({"utm": (e, nn), "top_m": round(top, 1), "cells": int(m.sum())})
    return out

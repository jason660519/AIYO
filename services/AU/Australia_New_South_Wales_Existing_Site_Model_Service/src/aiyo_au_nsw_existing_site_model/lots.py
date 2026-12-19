"""Lot identity for the subject site and each neighbour, and one file per neighbour lot."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

from aiyo_all_countries_shared.georeference import fit_rigid_2d, utm_to_wgs84, validate_neighbour_lot
from aiyo_all_countries_shared.georeference.cadastre import (
    NSW_CADASTRE_QUERY,
    NSW_PROPERTY_VIEWER,
    Fetch,
    lot_at,
    lot_by_id,
    normalise_lot_id,
)

from .frame import SiteFrame

SUBJECT = "SUBJECT"
NEIGHBOUR_DIR = "neighbours"


def _area(poly: list) -> float:
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))) / 2


def _closest_on_boundary(p: tuple, poly: list) -> tuple[float, float]:
    best, best_d = None, math.inf
    for a, b in zip(poly, poly[1:] + poly[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1.0)))
        q = (a[0] + t * dx, a[1] + t * dy)
        if (d := math.dist(p, q)) < best_d:
            best, best_d = q, d
    return best


def _boundary_gap(a: list, b: list) -> float:
    """Symmetric max vertex-to-edge distance; collinear vertices placed differently along an edge cost nothing."""
    return max(max(math.dist(p, _closest_on_boundary(p, b)) for p in a), max(math.dist(p, _closest_on_boundary(p, a)) for p in b))


def compare_boundaries(dp: list, cadastre: list, iterations: int = 20) -> dict:
    """Raw gap, then rigid ICP of the DP polygon onto the cadastre boundary to split position error from shape error."""
    moved = [tuple(p) for p in dp]
    for _ in range(iterations):
        fit = fit_rigid_2d([tuple(p) for p in dp], [_closest_on_boundary(p, cadastre) for p in moved])
        moved = [fit.apply(*p) for p in dp]
    return {
        "raw_gap_m": round(_boundary_gap([tuple(p) for p in dp], cadastre), 3),
        "position_shift_m": [round(v, 3) for v in fit.translation],
        "position_rotation_deg": round(fit.rotation_deg, 3),
        "shape_gap_after_fit_m": round(_boundary_gap(moved, cadastre), 3),
    }


def resolve_lots(
    control: dict,
    frame: SiteFrame,
    epsg: int,
    *,
    online: bool = True,
    fetch: Fetch | None = None,
    cache: Path | None = None,
) -> tuple[dict, list[str]]:
    """Look up the cadastral lot under the site centre and each neighbour probe point.

    Returns ({key: {lot_id, polygon_local, source}}, holds). Falls back to the cache when offline.
    """
    probes = {SUBJECT: frame.centre_local}
    by_id = {}
    for nb in control.get("neighbours", []):
        if nb.get("side") == SUBJECT:
            continue
        if nb.get("probe_local"):
            probes[nb["id"]] = tuple(nb["probe_local"])
        elif nb.get("lot_id"):
            by_id[nb["id"]] = nb["lot_id"]
    cached = json.loads(cache.read_text(encoding="utf-8")) if cache and cache.is_file() else {}
    lots, holds = {}, []
    queries = [(k, p, None) for k, p in probes.items()] + [(k, None, lid) for k, lid in by_id.items()]
    for key, probe, lot_id in queries:
        if online:
            try:
                if probe is not None:
                    lat, lon = utm_to_wgs84(*frame.to_utm(*probe), frame.zone, frame.south)
                    lot = lot_at(lat, lon, out_epsg=epsg, fetch=fetch)
                else:
                    lot = lot_by_id(lot_id, out_epsg=epsg, fetch=fetch)
            except Exception as exc:  # noqa: BLE001 - any outage falls back to the cache below
                holds.append(f"Cadastre lookup for {key} failed ({exc}); see {NSW_PROPERTY_VIEWER}")
            else:
                if lot is None:
                    holds.append(f"No cadastral lot found for {key} ({lot_id or probe}).")
                else:
                    lots[key] = {
                        "lot_id": lot.lot_id,
                        "polygon_local": [[round(v, 3) for v in frame.to_local(x, y)] for x, y in lot.polygon[:-1]],
                        "source": NSW_CADASTRE_QUERY,
                    }
                continue
        if key in cached:
            lots[key] = cached[key]
    if cache and lots and online:
        cache.write_text(json.dumps(lots, indent=1), encoding="utf-8")

    declared = {nb["id"]: nb.get("lot_id") for nb in control.get("neighbours", [])}
    declared[SUBJECT] = control.get("lot_id")
    for key, lot in lots.items():
        want = declared.get(key)
        if want and normalise_lot_id(want) != lot["lot_id"]:
            holds.append(f"{key}: control file says lot {want} but the cadastre returns {lot['lot_id']}.")
    for key in [*probes, *by_id]:
        if key not in lots and not declared.get(key):
            holds.append(f"{key}: lot ID unknown. Look it up at {NSW_PROPERTY_VIEWER}; do not ask the user.")
    return lots, holds


def cadastre_check(lots: dict, frame: SiteFrame) -> dict | None:
    subject = lots.get(SUBJECT)
    if not subject:
        return None
    return {
        "lot_id": subject["lot_id"],
        "polygon_local": subject["polygon_local"],
        "area_m2": round(_area(subject["polygon_local"]), 1),
        "dp_area_m2": round(_area(frame.lot_polygon), 1),
        **compare_boundaries(frame.lot_polygon, subject["polygon_local"]),
        "source": subject["source"],
        "note": "Cadastre (GDA2020) reprojected server-side to the model CRS. position_* is how far the orthophoto-fitted lot sits from the cadastre (drone GPS error); shape_gap_after_fit_m is the boundary shape mismatch once that is removed.",
    }


def slug(nb: dict) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", f"{nb['id']} {nb.get('street', '')}").strip("_")


def write_neighbour_files(out_dir: Path, control: dict, buildings: list[dict], lots: dict) -> list[str]:
    """One JSON per neighbour lot so options can include, exclude or amalgamate lots independently."""
    folder = out_dir / NEIGHBOUR_DIR
    folder.mkdir(exist_ok=True)
    by_id = {b["id"]: b for b in buildings}
    written = []
    for nb in control.get("neighbours", []):
        if nb.get("side") == SUBJECT:
            continue
        lot = lots.get(nb["id"], {})
        doc = {
            "schema": "aiyo.neighbour_lot",
            "version": "1.0.0",
            "id": nb["id"],
            "address": nb["address"],
            "lot_id": lot.get("lot_id") or (normalise_lot_id(nb["lot_id"]) if nb.get("lot_id") else None),
            "lot_id_source": lot.get("source") or ("control file" if nb.get("lot_id") else None),
            "side": nb["side"],
            "status": nb.get("status", "retain"),
            "lot_polygon_local": lot.get("polygon_local"),
            "building": by_id.get(nb["id"]),
        }
        validate_neighbour_lot(doc)
        name = slug(nb) + ".json"
        (folder / name).write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
        written.append(f"{NEIGHBOUR_DIR}/{name}")
    return written

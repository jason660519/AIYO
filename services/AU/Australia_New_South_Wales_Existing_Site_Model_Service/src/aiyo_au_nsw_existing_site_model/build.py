"""Assemble the existing-site-model contract from control points, point clouds and the orthophoto."""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path

from aiyo_all_countries_shared.georeference import read_webodm_georef, validate_existing_site_model

from . import CONTROL_FILE, LANDMARK_CACHE, LOT_CACHE, MODEL_FILE, ORTHO_TILE, OUTPUT_DIR
from .frame import SiteFrame, fit_site_frame
from .lots import cadastre_check, resolve_lots, write_neighbour_files
from .roofs import analyse_roof


SHAPE_GAP_HOLD_M = 1.0


def _r(v: float, nd: int = 3) -> float:
    return round(float(v), nd)


def extract_landmarks(control: dict, study: Path, centre_utm: tuple[float, float]) -> dict:
    """Run the point-cloud detectors once and cache raw UTM detections (frame independent)."""
    from . import pointcloud as pc

    cfg = control["pointcloud"]
    radius = float(cfg.get("radius_m", 70.0))
    e0, n0 = centre_utm
    primary = pc.load_cloud(study / cfg["primary"], e0, n0, radius)
    ga = pc.build_grid(primary, e0, n0, radius)
    raw: dict = {
        "centre_utm": [_r(e0), _r(n0)],
        "radius_m": radius,
        "primary": cfg["primary"],
        "primary_label": cfg.get("primary_label", "primary"),
        "check_label": cfg.get("check_label", "check"),
        "buildings": pc.detect_buildings(ga),
        "trees": pc.detect_trees(ga),
        "poles_primary": pc.detect_poles(primary, ga),
        "ground_z_primary": None,
    }
    if cfg.get("check"):
        check = pc.load_cloud(study / cfg["check"], e0, n0, radius)
        gb = pc.build_grid(check, e0, n0, radius)
        shift = pc.estimate_shift(ga, gb)
        raw["check"] = cfg["check"]
        raw["check_shift"] = shift
        raw["poles_check"] = [
            {**p, "utm": (p["utm"][0] + shift["de_m"], p["utm"][1] + shift["dn_m"])} for p in pc.detect_poles(check, gb)
        ]
    raw["_dtm"] = ga  # not serialised; used for the ground RL below
    return raw


def _ground_z(raw: dict, frame: SiteFrame) -> float | None:
    g = raw.pop("_dtm", None)
    if g is None:
        return raw.get("ground_z_primary")
    vals = []
    xs = [p[0] for p in frame.lot_polygon]
    ys = [p[1] for p in frame.lot_polygon]
    for i in range(9):
        for j in range(9):
            px = min(xs) + (max(xs) - min(xs)) * (i + 0.5) / 9
            py = min(ys) + (max(ys) - min(ys)) * (j + 0.5) / 9
            e, n = frame.to_utm(px, py)
            c = int((e - (g.e0 - g.radius)) / 0.25)
            r = int(((g.n0 + g.radius) - n) / 0.25)
            vals.append(float(g.dtm[r, c]))
    vals.sort()
    return _r(vals[len(vals) // 2], 2)


def _bbox_local(frame: SiteFrame, pts_utm: list) -> list[float]:
    loc = [frame.to_local(e, n) for e, n in pts_utm]
    xs = [p[0] for p in loc]
    ys = [p[1] for p in loc]
    return [_r(min(xs), 2), _r(min(ys), 2), _r(max(xs), 2), _r(max(ys), 2)]


def _in_box(px: float, py: float, box: list[float], margin: float = 0.0) -> bool:
    return box[0] - margin <= px <= box[2] + margin and box[1] - margin <= py <= box[3] + margin


def _raster_sampler(raster: dict, frame: SiteFrame, roof_only: bool = False):
    e0, n0 = raster["origin_utm"]
    cell, r0, c0, rows = raster["cell_m"], raster["r0"], raster["c0"], raster["hag"]
    mask = raster.get("roof_mask") if roof_only else None

    def sample(px: float, py: float) -> float | None:
        e, n = frame.to_utm(px, py)
        r = int((n0 - n) / cell) - r0
        c = int((e - e0) / cell) - c0
        if 0 <= r < len(rows) and 0 <= c < len(rows[0]):
            if mask is not None and not mask[r][c]:
                return None
            return rows[r][c]
        return None

    return sample


def _centroid(pts: list) -> tuple[float, float]:
    """Area centroid; a vertex average is dragged toward densely sampled kerb arcs on corner lots."""
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        k = x0 * y1 - x1 * y0
        a += k
        cx += (x0 + x1) * k
        cy += (y0 + y1) * k
    return cx / (3 * a), cy / (3 * a)


def _point_in_poly(px: float, py: float, pts: list) -> bool:
    inside = False
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def _clip_to_lot(hit: dict, frame: SiteFrame, poly: list, min_h: float = 2.5, step: float = 0.5) -> dict | None:
    """Point-cloud roof components merge across fences; keep only the cells inside this cadastral lot."""
    if not hit.get("raster"):
        return None
    sample = _raster_sampler(hit["raster"], frame, roof_only=True)
    x0, y0, x1, y1 = hit["box"]
    pts = []
    for i in range(int((x1 - x0) / step) + 1):
        for j in range(int((y1 - y0) / step) + 1):
            px, py = x0 + i * step, y0 + j * step
            if _point_in_poly(px, py, poly) and (h := sample(px, py)) is not None and h >= min_h:
                pts.append((px, py, h))
    if len(pts) * step * step < 20.0:
        return None
    hs = sorted(p[2] for p in pts)
    return {
        "box": [_r(min(p[0] for p in pts), 2), _r(min(p[1] for p in pts), 2), _r(max(p[0] for p in pts), 2), _r(max(p[1] for p in pts), 2)],
        "area_m2": _r(len(pts) * step * step, 1),
        "eave_m": _r(hs[int(len(hs) * 0.2)], 2),
        "ridge_m": _r(hs[min(len(hs) - 1, int(len(hs) * 0.98))], 2),
    }


def rationalise(raw: dict, control: dict, frame: SiteFrame) -> dict:
    win = control.get("landmark_window_local", [-35, -30, 55, 65])
    inside = lambda p: win[0] <= p[0] <= win[2] and win[1] <= p[1] <= win[3]  # noqa: E731

    buildings = []
    for b in raw["buildings"]:
        box = _bbox_local(frame, b["cells_utm"])
        centre = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
        if not inside(centre):
            continue
        buildings.append(
            {
                "box": box,
                "area_m2": b["area_m2"],
                "eave_m": b["eave_m"],
                "ridge_m": b["ridge_m"],
                "raster": b.get("raster"),
                "roof_rgb": b.get("roof_rgb"),
            }
        )
    named = []
    for nb in control.get("neighbours", []):
        if not nb.get("probe_local"):
            continue
        poly = nb.get("lot_polygon_local")
        candidates = [b for b in buildings if (poly or not b.get("named")) and _in_box(*nb["probe_local"], b["box"])]
        hit, clipped = None, None
        for b in candidates:
            clipped = _clip_to_lot(b, frame, poly) if poly else None
            if clipped or not poly:
                hit = b
                break
        if hit is None:
            continue
        hit["named"] = True
        stats = clipped or {"box": hit["box"], "area_m2": hit["area_m2"], "eave_m": hit["eave_m"], "ridge_m": hit["ridge_m"]}
        # Without a massing config nothing separates roof from overhanging canopy, so a tall spike is reported, not trusted.
        tree_spike = not nb.get("massing") and stats["ridge_m"] - stats["eave_m"] > 4.5
        x0, y0, x1, y1 = stats["box"]
        massing = None
        if nb.get("massing") and hit["raster"]:
            massing = analyse_roof(_raster_sampler(hit["raster"], frame), stats["box"], nb["massing"])
            if hit["roof_rgb"]:
                massing["roof_colour"] = "#%02x%02x%02x" % tuple(hit["roof_rgb"])
        named.append(
            {
                "massing": massing,
                "id": nb["id"],
                "address": nb["address"],
                "lot_id": nb.get("lot_id"),
                "side": nb["side"],
                "built_form": nb.get("built_form", ""),
                "status": nb.get("status", "retain"),
                "local": [_r((x0 + x1) / 2, 2), _r((y0 + y1) / 2, 2)],
                "utm": [_r(v) for v in frame.to_utm((x0 + x1) / 2, (y0 + y1) / 2)],
                "footprint_local": [[x0, y0], [x1, y0], [x1, y1], [x0, y1]],
                "roof_extent_m": [_r(x1 - x0, 2), _r(y1 - y0, 2)],
                "area_m2": stats["area_m2"],
                "eave_m": stats["eave_m"],
                "ridge_m": stats["ridge_m"],
                "source": "pointcloud:" + raw["primary_label"],
                "confidence": "estimated" if tree_spike else "detected",
                "clipped_to_lot": clipped is not None,
                "note": "Roof outline incl. eaves, porches and balconies; walls sit inside this box.",
            }
        )
    context = [
        {
            "id": f"CTX{i:02d}",
            "address": "Context building (address unverified)",
            "side": "CONTEXT",
            "status": "retain",
            "local": [_r((b["box"][0] + b["box"][2]) / 2, 2), _r((b["box"][1] + b["box"][3]) / 2, 2)],
            "utm": [_r(v) for v in frame.to_utm((b["box"][0] + b["box"][2]) / 2, (b["box"][1] + b["box"][3]) / 2)],
            "footprint_local": [[b["box"][0], b["box"][1]], [b["box"][2], b["box"][1]], [b["box"][2], b["box"][3]], [b["box"][0], b["box"][3]]],
            "area_m2": b["area_m2"],
            "eave_m": b["eave_m"],
            "ridge_m": b["ridge_m"],
            "source": "pointcloud:" + raw["primary_label"],
            "confidence": "detected",
        }
        for i, b in enumerate((b for b in buildings if not b.get("named") and b["area_m2"] >= 60), 1)
    ]
    boxes = [b["box"] for b in buildings]

    trees = []
    for i, t in enumerate(raw["trees"], 1):
        px, py = frame.to_local(*t["utm"])
        if not inside((px, py)) or any(_in_box(px, py, b, -0.5) for b in boxes):
            continue
        on_lot = frame.contains(px, py)
        trees.append(
            {
                "id": f"T{len(trees) + 1:02d}",
                "local": [_r(px, 2), _r(py, 2)],
                "utm": [_r(v) for v in t["utm"]],
                "height_m": t["height_m"],
                "crown_r_m": t["crown_r_m"],
                "on_subject_lot": on_lot,
                "status": "remove_with_redevelopment" if on_lot else "retain",
                "kind": "street_tree" if py < 0 else "neighbour_tree" if not on_lot else "subject_lot_tree",
                "source": "pointcloud:" + raw["primary_label"],
                "confidence": "detected",
            }
        )

    poles = []
    candidates = [("check", p) for p in raw.get("poles_check", [])] + [("primary", p) for p in raw["poles_primary"]]
    for src, p in candidates:
        px, py = frame.to_local(*p["utm"])
        if not inside((px, py)) or p["cells"] > 24 or frame.contains(px, py):
            continue
        if any(_in_box(px, py, b, 1.0) for b in boxes):
            continue
        if any(math.hypot(px - t["local"][0], py - t["local"][1]) < t["crown_r_m"] for t in trees):
            continue
        if any(math.hypot(px - q["local"][0], py - q["local"][1]) < 4.0 for q in poles):
            continue
        poles.append(
            {
                "id": f"POLE{len(poles) + 1:02d}",
                "kind": "power_pole",
                "local": [_r(px, 2), _r(py, 2)],
                "utm": [_r(v) for v in p["utm"]],
                "top_m": p["top_m"],
                "source": "pointcloud:" + raw[f"{src}_label"],
                "confidence": "detected" if src == "check" or p["top_m"] >= 8 else "estimated",
                "note": "Base located by vertical point continuity; owner (Endeavour Energy) and exact base to be pegged on site.",
            }
        )
    # Photogrammetry does not reconstruct conductors: infer spans between poles that share a verge line.
    wires = []
    verge = sorted((p for p in poles if p["confidence"] == "detected" or p["top_m"] >= 5), key=lambda p: p["local"][0])
    for a, b in zip(verge, verge[1:]):
        span = math.dist(a["local"], b["local"])
        if abs(a["local"][1] - b["local"][1]) < 1.5 and 20 <= span <= 60:
            wires.append(
                {
                    "id": f"WIRE_{a['id']}_{b['id']}",
                    "from": a["id"],
                    "to": b["id"],
                    "span_m": _r(span, 1),
                    "confidence": "estimated",
                    "note": "Route inferred from pole alignment; conductor count, height and sag not measured.",
                }
            )
    return {"poles": poles, "trees": trees, "buildings": named + context, "wires": wires}


def build_model(study: Path, *, pointcloud: bool = True, ortho: bool = True, cadastre: bool = True, fetch=None) -> dict:
    study = study.resolve()
    out_dir = study / OUTPUT_DIR
    control = json.loads((out_dir / CONTROL_FILE).read_text(encoding="utf-8"))
    frame, cps, gt = fit_site_frame(control, study)

    cache = out_dir / LANDMARK_CACHE
    if pointcloud and control.get("pointcloud"):
        raw = extract_landmarks(control, study, frame.centre_utm)
        raw["ground_z_primary"] = _ground_z(raw, frame)
        cache.write_text(json.dumps(raw, indent=1), encoding="utf-8")
    elif cache.is_file():
        raw = json.loads(cache.read_text(encoding="utf-8"))
    else:
        raw = None
    epsg = int(control["crs"]["epsg"])
    lots, lot_holds = resolve_lots(control, frame, epsg, online=cadastre, fetch=fetch, cache=out_dir / LOT_CACHE)
    for nb in control.get("neighbours", []):
        if not nb.get("probe_local") and nb["id"] in lots:
            poly = lots[nb["id"]]["polygon_local"]
            nb["probe_local"] = list(_centroid(poly))
        if nb["id"] in lots and nb.get("side") != "SUBJECT":
            nb["lot_polygon_local"] = lots[nb["id"]]["polygon_local"]
    landmarks = rationalise(raw, control, frame) if raw else {"poles": [], "trees": [], "buildings": [], "wires": []}
    for b in landmarks["buildings"]:
        if b["id"] in lots:
            b["lot_id"] = lots[b["id"]]["lot_id"]
    neighbour_files = write_neighbour_files(out_dir, control, landmarks["buildings"], lots)
    cad = cadastre_check(lots, frame)
    if cad and cad["shape_gap_after_fit_m"] > SHAPE_GAP_HOLD_M:
        lot_holds.append(
            f"Lot shape differs from the NSW cadastre by {cad['shape_gap_after_fit_m']} m after fitting; "
            "re-check the design_parameters lot polygon before boundary-sensitive design."
        )

    webodm = None
    wcfg = control.get("webodm")
    if wcfg and (study / wcfg["georef"]).is_file():
        geo = read_webodm_georef(study / wcfg["georef"])
        webodm = {
            "glb": wcfg.get("glb"),
            "crs": geo.crs,
            "offset_utm": [geo.offset_e, geo.offset_n],
            "up_axis": "Z",
            "ground_z": raw.get("ground_z_primary") if raw else None,
            "ground_z_note": "WebODM ellipsoidal height from the same flight; not AHD.",
        }

    tile = None
    if ortho and gt is not None:
        from .ortho import build_ortho_tile

        tile = build_ortho_tile(study / control["orthophoto"], gt, frame.centre_utm, out_dir / ORTHO_TILE)
    elif (out_dir / MODEL_FILE).is_file():
        tile = json.loads((out_dir / MODEL_FILE).read_text(encoding="utf-8")).get("orthophoto_tile")

    lat, lon = frame.centre_wgs84
    holds = list(control.get("holds", [])) + lot_holds
    shift = raw.get("check_shift") if raw else None
    payload = {
        "schema": "aiyo.existing_site_model",
        "version": "1.0.0",
        "site_id": control["site_id"],
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "crs": {
            "epsg": int(control["crs"]["epsg"]),
            "utm_zone": frame.zone,
            "south": frame.south,
            "note": control["crs"].get("note", ""),
        },
        "local_frame": {
            "lot_polygon": frame.lot_polygon,
            "origin": control.get("local_origin", "lot vertex 0"),
            "x_axis": control.get("x_axis", "from the x0 boundary along the frontage"),
            "y_axis": control.get("y_axis", "from the street frontage toward the rear"),
        },
        "frame": {
            "rotation_grid_deg": _r(frame.fit.rotation_deg, 4),
            "grid_convergence_deg": _r(frame.convergence_deg, 4),
            "site_bearing_true_deg": _r(frame.bearing_true_deg, 4),
            "site_centre_local": [_r(v, 4) for v in frame.centre_local],
            "site_centre_utm": [_r(v) for v in frame.centre_utm],
            "site_centre_wgs84": [_r(lat, 7), _r(lon, 7)],
            "rms_m": _r(frame.fit.rms_m),
            "max_residual_m": _r(max(frame.fit.residuals_m)),
            "method": "Least-squares rotation + translation (no scale) of the DP lot polygon onto orthophoto-digitised fence corners",
        },
        "control_points": cps,
        "webodm": webodm,
        "orthophoto_tile": tile,
        "independent_check": None
        if shift is None
        else {
            "dataset": raw["check"],
            "shift_to_primary_m": [shift["de_m"], shift["dn_m"]],
            "ground_dz_m": shift["dz_m"],
            "mean_abs_hag_diff_m": shift["mean_abs_hag_diff_m"],
            "note": "Second, independent WebODM flight registered onto the primary by height-above-ground correlation.",
        },
        "landmarks": landmarks,
        "cadastre": cad,
        "neighbour_files": neighbour_files,
        "sources": control.get("sources", []),
        "holds": holds,
    }
    validate_existing_site_model(payload)
    (out_dir / MODEL_FILE).write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    return payload

"""Parametric 3D scene payload builder for the aiyo-draw /3d Three.js viewer."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from aiyo_all_countries_shared.georeference import validate_existing_site_model
from aiyo_all_countries_shared.landscape import LayoutInput, Rect, auto_layout, validate_landscape
from aiyo_au_nsw_shared.functions.landscape_controls import adg_deep_soil_min_dim, check_landscape

from .options import PREFIX, discover_options, label, option_court, read_option
from .parking import union_parking
from .site_frame import penrith_june21_sun_vector, site_rotation


def _dedup_orthogonal(pts: list[list[float]]) -> list[list[float]]:
    out: list[list[float]] = []
    for x, y in pts:
        rx, ry = round(float(x), 3), round(float(y), 3)
        if not out or abs(out[-1][0] - rx) > 1e-4 or abs(out[-1][1] - ry) > 1e-4:
            out.append([rx, ry])
    return out


SITE_MODEL_DIR = "02_Site_Intelligence/existing_site_model"


def load_site_model(study: Path | None, validate: bool = True) -> dict:
    """Read the Existing Site Model Service contract; empty when the study has not been georeferenced."""
    if study is None:
        return {}
    path = study.resolve() / SITE_MODEL_DIR / "existing_site_model.json"
    if not path.is_file():
        return {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    if validate:
        validate_existing_site_model(payload)
    return payload


VERGE_CLEARANCE_M = 1.0  # HOLD: confirm against Penrith DCP / AS 2890.1 / Endeavour Energy before treating as a rule


def driveway_conflicts(sm: dict, b1_parking: dict) -> list[dict]:
    """Verge objects in the crossover corridor (between the title boundary and the kerb). Any hit is a FAIL."""
    drive = b1_parking.get("ground_driveway") or {}
    if "x" not in drive or "w" not in drive:
        return []
    x0, x1 = drive["x"] - VERGE_CLEARANCE_M, drive["x"] + drive["w"] + VERGE_CLEARANCE_M
    centre = drive["x"] + drive["w"] / 2
    lm = sm["landmarks"]
    found = []
    candidates = [(p, "power pole", 0.0) for p in lm["poles"]]
    candidates += [(t, "street tree", t.get("crown_r_m", 0) * 0.3) for t in lm["trees"] if t.get("kind") == "street_tree"]
    for obj, kind, reach in candidates:
        px, py = obj["local"]
        if -6.0 < py < 0 and x0 - reach <= px <= x1 + reach:
            found.append(
                {
                    "id": obj["id"],
                    "kind": kind,
                    "local": [px, py],
                    "severity": "FAIL",
                    "offset_from_centreline_m": round(abs(px - centre), 2),
                    "message": (
                        f"FAIL: {obj['id']} {kind} in the Union Rd verge is {abs(px - centre):.2f} m from the "
                        f"{drive.get('side', '').lower()} driveway centreline ({abs(py):.1f} m north of the boundary). "
                        "Relocate it (owner approval) or move the driveway."
                    ),
                }
            )
    return found


def build_landscape(
    fixture_id: str, vertices: list, building: dict, b1_parking: dict, site_area: float, court: dict | None = None
) -> dict:
    """Concept landscape: deep soil outside the basement, trees where their soil fits, shrubs on strips and slab."""
    drive = b1_parking.get("ground_driveway") or {}
    hard = []
    if "x" in drive:
        hard.append(Rect(drive["x"], min(drive["y"], 0.0), drive["w"], drive["y"] + drive["d"] - min(drive["y"], 0.0), "driveway"))
    lift = b1_parking.get("car_lift")
    if lift:
        hard.append(Rect(lift["x"], lift["y"], lift["w"], lift["d"], "driveway"))
    if court:
        paved = [court["aisle"], *court["bays"], *([court["shared_zone"]] if court["shared_zone"] else []), *court["rooms"]]
        hard += [Rect(r["x"], r["y"], r["w"], r["d"], "driveway") for r in paved]
    # Pedestrian path to the lobby on the half of the frontage the driveway does not use.
    bx, bw, by = building["x"], building["width"], building["y"]
    east_drive = drive.get("side") == "EAST" or ("x" in drive and drive["x"] + drive["w"] / 2 < bx + bw / 2)
    path_cx = bx + bw * (0.75 if east_drive else 0.25)
    hard.append(Rect(path_cx - 0.9, 0.0, 1.8, by, "path"))
    exc = b1_parking.get("excavation")
    layout = auto_layout(
        LayoutInput(
            lot=[list(v) for v in vertices],
            building=Rect(bx, by, bw, building["depth"]),
            structure_below=[Rect(exc["x"], exc["y"], exc["w"], exc["d"])] if exc else [],
            hardscape=hard,
            deep_soil_min_dim_m=adg_deep_soil_min_dim(site_area),
        )
    )
    payload = {
        "schema": "aiyo.landscape",
        "version": "1.0.0",
        "option_id": fixture_id,
        "generated_by": "aiyo_all_countries_shared.landscape.auto_layout (concept, not a landscape plan)",
        **layout,
    }
    payload["checks"] = check_landscape(payload)
    validate_landscape(payload)
    return payload


def _site_model_payload(sm: dict, site_vertices: list, b1_parking: dict) -> tuple[dict | None, list[str]]:
    if not sm:
        return None, []
    holds = []
    lot = sm["local_frame"]["lot_polygon"]
    drift = max(
        (math.dist(a, b) for a, b in zip(lot, site_vertices)),
        default=0.0,
    )
    if len(lot) != len(site_vertices) or drift > 0.05:
        holds.append(f"Lot polygon differs from the georeferenced existing site model by {drift:.2f} m")
    conflicts = driveway_conflicts(sm, b1_parking)
    holds.extend(c["message"] for c in conflicts)
    tile = sm.get("orthophoto_tile")
    return {
        "frame": sm["frame"],
        "crs": sm["crs"],
        "control_points": sm["control_points"],
        "landmarks": sm["landmarks"],
        "independent_check": sm.get("independent_check"),
        "webodm": sm.get("webodm"),
        "orthophoto": None if not tile else {"url": "/api/assets/ortho.jpg", **tile},
        "holds": sm.get("holds", []),
        "generated_at": sm.get("generated_at"),
        "conflicts": conflicts,
    }, holds


def resolve_study_assets(study: Path | None) -> dict[str, Path]:
    """Locate optional point-cloud JSON and GLB assets across legacy or 4-layer layouts."""
    assets: dict[str, Path] = {}
    if study is None:
        return assets
    root = study.resolve()
    if not root.exists():
        return assets

    pc_candidates = (
        root / "02_Site_Intelligence/local_pointcloud_analysis/site_geometry_pointcloud.json",
        root / "CADs/Parameters/site_geometry_pointcloud.json",
    )
    for path in pc_candidates:
        if path.is_file():
            assets["pointcloud_json"] = path
            break

    webodm_candidates = (
        root
        / "01_User_Input/02_Survey_and_PointCloud/WebODM 9-19-2018-all/odm_texturing/odm_textured_model_geo.glb",
        root / "CADs/PointCloud/odm_textured_model_geo.glb",
    )
    for path in webodm_candidates:
        if path.is_file():
            assets["webodm_glb"] = path
            break

    site_model_dir = root / SITE_MODEL_DIR
    if (site_model_dir / "existing_site_model.json").is_file():
        assets["site_model_json"] = site_model_dir / "existing_site_model.json"
        tile = load_site_model(study, validate=False).get("orthophoto_tile") or {}
        if tile.get("file") and (site_model_dir / tile["file"]).is_file():
            assets["ortho_tile"] = site_model_dir / tile["file"]

    sculta_candidates = (
        root / "03_Development_Options/Option_G9_Apartment/02_Local_3D_Models/Sculta/APT_9S_Sculta_Massing_R01.glb",
        root / "CADs/Sculta/APT_9S_Sculta_Massing_R01.glb",
    )
    for path in sculta_candidates:
        if path.is_file():
            assets["sculta_glb"] = path
            break

    return assets


def _level_sheet_id(level_id: str) -> str:
    if level_id == "B1":
        return "A-151"
    if level_id == "G":
        return "A-100"
    if level_id in ("L1", "L2", "L3", "L4"):
        return "A-101"
    if level_id in ("L5", "L6", "L7", "L8"):
        return "A-102"
    if level_id == "L9":
        return "A-103"
    if level_id == "ROOF":
        return "A-104"
    return "A-101"


def _build_b1_parking(
    m: Any,
    fixture_id: str,
    site_frontage: float,
    site_depth: float,
) -> dict[str, Any]:
    is_union = fixture_id in ("sample_g9", "study")
    if is_union:
        return union_parking(m)

    # Generic case-agnostic layout scaled to lot dimensions
    exc_w = round(max(12.0, min(site_frontage - 2.0, m.w + 2.4)), 2)
    exc_d = round(max(18.0, min(site_depth - 6.0, m.depth + 2.0)), 2)
    exc_x = round((site_frontage - exc_w) / 2.0, 2)
    exc_y = round(max(2.0, m.y - 1.0), 2)
    lift_w, lift_d = 3.4, 6.0
    lift_x = round(exc_x + exc_w - 4.2, 2)
    lift_y = round(exc_y + 1.0, 2)
    lift_cx = round(lift_x + lift_w / 2.0, 3)
    lift_cy = round(lift_y + lift_d / 2.0, 3)
    lift = {"cx": lift_cx, "cy": lift_cy, "x": lift_x, "y": lift_y, "w": lift_w, "d": lift_d}
    ground_driveway = {
        "x": round(lift_cx - 1.8, 2),
        "y": -6.5,
        "w": 3.6,
        "d": round(lift_y - (-6.5), 3),
        "entry_path": [[lift_cx, -6.5], [lift_cx, lift_cy]],
    }
    aisle_y = round(exc_y + exc_d * 0.5, 2)
    aisles = [
        {
            "id": "aisle_1",
            "label": "Central Lateral Transfer Aisle",
            "x": round(exc_x + 0.3, 2),
            "y": round(aisle_y - 2.6, 2),
            "w": round(exc_w - 0.6, 2),
            "d": 5.2,
            "center_y": aisle_y,
        }
    ]
    bays_15 = []
    cols_row = max(3, int((exc_w - 1.6) // 2.6))
    idx = 1
    for row_idx, ry in enumerate((exc_y + 1.4, exc_y + exc_d - 6.2), start=1):
        for c in range(cols_row):
            bx = round(exc_x + 0.8 + c * 2.55, 2)
            if row_idx == 1 and bx + 1.85 > lift["x"] - 0.5:
                continue
            cx = round(bx + 1.85 / 2.0, 3)
            cy = round(ry + 4.80 / 2.0, 3)
            path = _dedup_orthogonal([[lift_cx, lift_cy], [lift_cx, aisle_y], [cx, aisle_y], [cx, cy]])
            bays_15.append(
                {
                    "id": f"P{idx:02d}",
                    "row": row_idx,
                    "cx": cx,
                    "cy": cy,
                    "x": bx,
                    "y": round(ry, 2),
                    "w": 1.85,
                    "d": 4.80,
                    "path": path,
                }
            )
            idx += 1
    bays_18 = list(bays_15)
    mid_y = round(aisle_y - 2.4, 2)
    for c in range(max(2, cols_row - 1)):
        bx = round(exc_x + 0.8 + c * 2.25, 2)
        cx = round(bx + 1.85 / 2.0, 3)
        cy = round(mid_y + 4.80 / 2.0, 3)
        path = _dedup_orthogonal([[lift_cx, lift_cy], [lift_cx, aisle_y], [cx, aisle_y], [cx, cy]])
        bays_18.append(
            {
                "id": f"P{idx:02d}",
                "row": 3,
                "cx": cx,
                "cy": cy,
                "x": bx,
                "y": mid_y,
                "w": 1.85,
                "d": 4.80,
                "path": path,
            }
        )
        idx += 1

    return {
        "elevation_m": -3.2,
        "depth_m": 3.2,
        "excavation": {
            "x": exc_x,
            "y": exc_y,
            "w": exc_w,
            "d": exc_d,
            "area_m2": round(exc_w * exc_d, 2),
        },
        "car_lift": lift,
        "ground_driveway": ground_driveway,
        "aisles": aisles,
        "transfer_beam_mm": 1200,
        "options": {
            "option_b_15": {
                "id": "option_b_15",
                "label": f"Option B: {len(bays_15)}-Bay Safe",
                "count": len(bays_15),
                "clearance": ">= 350 mm (recommended)",
                "status": "RECOMMENDED",
                "bays": bays_15,
            },
            "option_a_18": {
                "id": "option_a_18",
                "label": f"Option A: {len(bays_18)}-Bay Tight",
                "count": len(bays_18),
                "clearance": "145 mm (tight)",
                "status": "TIGHT",
                "bays": bays_18,
            },
        },
    }


def _build_streets(
    fixture_id: str,
    site_frontage: float,
    site_depth: float,
    profile: dict[str, Any],
) -> list[dict[str, Any]]:
    is_union = fixture_id in ("sample_g9", "study")
    if is_union:
        return [
            {
                "id": "union_road",
                "name": "UNION ROAD (NORTH FRONTAGE)",
                "side": "NORTH",
                "x": -38.0,
                "y": -11.5,
                "w": 112.0,
                "d": 9.0,
            },
            {
                "id": "vista_street",
                "name": "VISTA STREET (SOUTH REAR)",
                "side": "SOUTH",
                "x": -38.0,
                "y": 69.0,
                "w": 112.0,
                "d": 8.0,
            },
            {
                "id": "worth_street",
                "name": "WORTH STREET (EAST)",
                "side": "EAST",
                "x": -34.0,
                "y": -11.5,
                "w": 8.0,
                "d": 88.5,
            },
        ]
    street = str(profile.get("street", "FRONT STREET")).upper()
    rear = str(profile.get("rear", "REAR LANE")).upper()
    return [
        {
            "id": "front_street",
            "name": f"{street} (NORTH FRONTAGE)",
            "side": "NORTH",
            "x": -22.0,
            "y": -10.5,
            "w": site_frontage + 44.0,
            "d": 8.5,
        },
        {
            "id": "rear_street",
            "name": f"{rear} (SOUTH REAR)",
            "side": "SOUTH",
            "x": -22.0,
            "y": site_depth + 4.0,
            "w": site_frontage + 44.0,
            "d": 6.5,
        },
    ]


def _build_neighbours(
    fixture_id: str,
    site_frontage: float,
    pointcloud_path: Path | None,
) -> list[dict[str, Any]]:
    # Local parameter frame (design_parameters.json):
    #   x = 0 is EAST boundary (60 Union Rd, townhouses),
    #   x = frontage is WEST boundary (66 Union Rd, apartments),
    #   y = 0 is NORTH frontage (Union Rd), y increases SOUTH toward rear (Vista St).
    is_union = fixture_id in ("sample_g9", "study")
    if not is_union:
        return [
            {
                "id": "east",
                "label": "East Neighbour",
                "built_form": "2F Residential",
                "side": "EAST",
                "units": 2,
                "balconies_side": None,
                "x": -15.5,
                "y": 6.0,
                "w": 11.0,
                "d": 18.0,
                "eave_m": 6.0,
                "ridge_m": 7.5,
                "wall_to_fence_m": 4.5,
                "wall_to_wall_m": 7.5,
                "balcony_clearance_m": None,
                "provenance": "Synthetic Fixture",
                "color": "#d9d2c5",
                "sheet_id": "A-040",
            },
            {
                "id": "west",
                "label": "West Neighbour",
                "built_form": "3F Apartment",
                "side": "WEST",
                "units": 1,
                "balconies_side": "EAST",
                "x": round(site_frontage + 3.5, 2),
                "y": 7.0,
                "w": 11.0,
                "d": 20.0,
                "eave_m": 9.2,
                "ridge_m": 10.6,
                "wall_to_fence_m": 3.5,
                "wall_to_wall_m": 6.5,
                "balcony_clearance_m": None,
                "provenance": "Synthetic Fixture",
                "color": "#c9a89a",
                "sheet_id": "A-040",
            },
        ]

    east_eave, east_ridge = 6.3, 7.7
    east_w2f, east_w2w = 6.45, 9.45
    west_eave, west_ridge = 9.8, 12.9
    west_w2f, west_w2w = 3.35, 6.35
    west_balcony_txt = "4.80-5.25"
    prov = "Point-Cloud 2018 (cached)"

    if pointcloud_path and pointcloud_path.is_file():
        pc = json.loads(pointcloud_path.read_text(encoding="utf-8"))
        nbrs = pc.get("neighbours", {})
        e = nbrs.get("60_Union_Rd_East", {})
        w = nbrs.get("66_Union_Rd_West", {})
        east_eave = float(e.get("measured_eave_height_m", east_eave))
        east_ridge = float(e.get("measured_ridge_height_m", east_ridge))
        east_w2f = float(e.get("main_2f_wall_to_64_fence_m", east_w2f))
        east_w2w = float(e.get("wall_to_wall_to_2f_main_wall_m", east_w2w))
        west_eave = float(w.get("measured_eave_height_m", west_eave))
        west_ridge = float(w.get("measured_ridge_height_m", west_ridge))
        west_w2f = float(w.get("main_wall_to_64_fence_m", west_w2f))
        west_w2w = float(w.get("wall_to_wall_to_main_wall_m", west_w2w))
        b_range = w.get("wall_to_wall_to_balcony_m")
        if isinstance(b_range, list) and len(b_range) == 2:
            west_balcony_txt = f"{b_range[0]:.2f}-{b_range[1]:.2f}"
        prov = "Point-Cloud 2018 (live)"

    return [
        {
            "id": "east",
            "label": "60 Union Rd (East)",
            "built_form": "5x 2F Townhouses (SP21164)",
            "side": "EAST",
            "units": 5,
            "balconies_side": None,
            "x": round(-(east_w2f + 12.6), 2),
            "y": 6.0,
            "w": 12.6,
            "d": 29.0,
            "eave_m": east_eave,
            "ridge_m": east_ridge,
            "wall_to_fence_m": east_w2f,
            "wall_to_wall_m": east_w2w,
            "balcony_clearance_m": None,
            "provenance": prov,
            "color": "#ddd5c7",
            "sheet_id": "A-040",
        },
        {
            "id": "west",
            "label": "66 Union Rd (West)",
            "built_form": "3F Red-Brick Apartments (DP880723)",
            "side": "WEST",
            "units": 1,
            "balconies_side": "EAST",
            "x": round(site_frontage + west_w2f, 2),
            "y": 5.8,
            "w": 14.0,
            "d": 24.5,
            "eave_m": west_eave,
            "ridge_m": west_ridge,
            "wall_to_fence_m": west_w2f,
            "wall_to_wall_m": west_w2w,
            "balcony_clearance_m": west_balcony_txt,
            "provenance": prov,
            "color": "#b87a64",
            "sheet_id": "A-040",
        },
    ]


def validate_geo_orientation(payload: dict[str, Any]) -> None:
    """Assert geographic frame invariants before emitting 3D scene data."""
    cx = float(payload["site"]["frontage_m"]) / 2.0
    cy = float(payload["site"]["depth_m"]) / 2.0

    def to_world(px: float, py: float) -> tuple[float, float]:
        # Canonical right-handed frame: +X = East, -X = West, -Z = North, +Z = South
        a = math.radians(payload["compass"]["approx_bearing_deg"])
        x, z = cx - px, py - cy
        return x * math.cos(a) + z * math.sin(a), z * math.cos(a) - x * math.sin(a)

    for nb in payload["neighbours"]:
        wx, _ = to_world(nb["x"] + nb["w"] / 2.0, nb["y"] + nb["d"] / 2.0)
        if nb["side"] == "EAST" and wx <= 0:
            raise ValueError(f"East neighbour '{nb['label']}' mapped to west world_x={wx:.2f}")
        if nb["side"] == "WEST" and wx >= 0:
            raise ValueError(f"West neighbour '{nb['label']}' mapped to east world_x={wx:.2f}")

    for st in payload["streets"]:
        wx, wz = to_world(st["x"] + st["w"] / 2.0, st["y"] + st["d"] / 2.0)
        if st["side"] == "NORTH" and wz >= 0:
            raise ValueError(f"North street '{st['name']}' mapped to south world_z={wz:.2f}")
        if st["side"] == "SOUTH" and wz <= 0:
            raise ValueError(f"South street '{st['name']}' mapped to north world_z={wz:.2f}")
        if st["side"] == "EAST" and wx <= 0:
            raise ValueError(f"East street '{st['name']}' mapped to west world_x={wx:.2f}")
        if st["side"] == "WEST" and wx >= 0:
            raise ValueError(f"West street '{st['name']}' mapped to east world_x={wx:.2f}")


def build_model3d_payload(
    fixture_id: str = "sample_g9",
    rev: str = "R00",
    study: Path | None = None,
) -> dict[str, Any]:
    """Build the JSON payload consumed by /3d (Three.js parametric viewer)."""
    from .catalog import get_fixture_context

    ctx = get_fixture_context(fixture_id, rev=rev, study=study)
    m = ctx.model
    profile = m.profile or {}
    is_option = fixture_id.startswith(PREFIX)
    # Union Road context (streets, neighbours) applies to the case's options; the G+9 figures below do not.
    is_union = fixture_id in ("sample_g9", "study")
    context_id = "study" if is_option else fixture_id
    design = m.source["design"]
    court = option_court(m) if is_option else None

    xs = [float(vx) for vx, _ in m.vertices]
    ys = [float(vy) for _, vy in m.vertices]
    site_frontage = round(max(xs) - min(xs), 3)
    site_depth = round(max(ys) - min(ys), 3)

    setback_deduction = 43.74 if is_union else 0.0
    gfa_screen = round(m.gfa - setback_deduction, 2)
    if is_option:
        gfa_screen = design["metrics"]["gfa_total_m2"]
    fsr_screen = round(gfa_screen / m.area, 3)
    fsr_control = 2.86 if is_union else 2.2
    height_control_m = 28.6 if is_union else 21.0
    if is_option:
        fsr_control, height_control_m = design["target_fsr"], design["height_control_m"]
    core_overrun_m = float(profile.get("preview_top", round(m.top + 1.0, 2)))

    levels: list[dict[str, Any]] = [
        {
            "id": "B1",
            "label": "B1 EV Parking",
            "elevation_m": -3.2,
            "height_m": 3.2,
            "front_setback_delta_m": 0.0,
            "dwellings": [],
            "sheet_id": _level_sheet_id("B1"),
        }
    ]
    if is_option:
        levels = []
    for lv in m.levels:
        lid = lv["id"]
        delta = 0.0
        if is_union:
            if lid == "L8":
                delta = 1.45
            elif lid == "L9":
                delta = 2.60
        levels.append(
            {
                "id": lid,
                "label": f"{lid} Retail, lobby & EV" if is_option and lid == "G" else f"{lid} Ground Lobby" if lid == "G" else f"{lid} Apartments",
                "elevation_m": round(float(lv["elevation_m"]), 3),
                "height_m": round(float(lv["height_m"]), 3),
                "front_setback_delta_m": delta,
                "dwellings": [[str(t), float(a)] for t, a in lv["dwellings"]],
                "sheet_id": _level_sheet_id(lid),
            }
        )
    levels.append(
        {
            "id": "ROOF",
            "label": "ROOF & Core Overrun",
            "elevation_m": round(float(m.top), 3),
            "height_m": round(max(0.4, core_overrun_m - float(m.top)), 3),
            "front_setback_delta_m": 2.60 if is_union else 0.0,
            "dwellings": [],
            "sheet_id": _level_sheet_id("ROOF"),
        }
    )

    study_assets = resolve_study_assets(study) if context_id == "study" else {}
    streets = _build_streets(context_id, site_frontage, site_depth, profile)
    neighbours = _build_neighbours(
        context_id,
        site_frontage,
        study_assets.get("pointcloud_json"),
    )
    if court:
        lane = court["lane"]
        b1_parking = {"ground_driveway": {**lane, "side": court["side"]}}
    else:
        b1_parking = _build_b1_parking(m, fixture_id, site_frontage, site_depth)
    site_model, site_model_holds = _site_model_payload(
        load_site_model(study) if context_id == "study" else {},
        [[float(x), float(y)] for x, y in m.vertices],
        b1_parking,
    )
    compass = {
        "frontage_faces": "NORTH",
        "rear_faces": "SOUTH",
        "x0_side": "EAST",
        "xmax_side": "WEST",
        "approx_bearing_deg": site_rotation(m),
        "north_reference": (
            f"Map fit RMS {site_model['frame']['rms_m']:.2f} m + grid convergence "
            f"{site_model['frame']['grid_convergence_deg']:+.2f}°"
            if site_model
            else "R01 approximate north" if is_union or is_option else "Project north"
        ),
        "solar_vectors": [penrith_june21_sun_vector(9 + i / 4) for i in range(25)],
        "world_axes": {
            "north": "-Z",
            "south": "+Z",
            "east": "+X",
            "west": "-X",
            "up": "+Y",
        },
    }

    height_delta = round(float(m.top) - height_control_m, 2)
    fsr_delta = round(fsr_screen - fsr_control, 3)

    # An option's control envelope may rest on bonuses nobody has confirmed, so it never reads as a plain OK.
    within = "CONDITIONAL" if is_option else "OK"
    metrics = [
        {"label": "Site Area", "value": f"{m.area:.1f} m2", "provenance": str(profile.get("lot")) if is_option else "DP 152527" if is_union else "Fixture", "tone": "ok"},
        {"label": "GFA (screen)", "value": f"{gfa_screen:,.2f} m2", "provenance": "Proxy" if is_option else "Parametric R07", "tone": "approx"},
        {
            "label": "FSR vs Control",
            "value": f"{fsr_screen:.3f} vs {fsr_control:.3f} ({fsr_delta:+.3f})",
            "provenance": "HOLD" if fsr_delta > 0 else within,
            "tone": "hold" if fsr_delta > 0 else "approx" if is_option else "ok",
        },
        {
            "label": "Roof Height",
            "value": f"{m.top:.2f} m vs {height_control_m:.2f} m ({height_delta:+.2f} m)",
            "provenance": "HOLD" if height_delta > 0 else within,
            "tone": "hold" if height_delta > 0 else "approx" if is_option else "ok",
        },
        {
            "label": "Core Overrun",
            "value": f"{core_overrun_m:.2f} m",
            "provenance": "HOLD" if core_overrun_m > height_control_m else within,
            "tone": "hold" if core_overrun_m > height_control_m else "approx",
        },
        {"label": "Core Area", "value": f"{m.core_area_m2:.2f} m2", "provenance": "Dual-Stair", "tone": "approx"},
        {"label": "Dwellings", "value": f"{m.unit_count} units", "provenance": "Parametric", "tone": "ok"},
        {"label": "EV bays at grade", "value": f"{len(court['bays'])} (no basement)", "provenance": "HOLD", "tone": "hold"}
        if court
        else {"label": "B1 Excavation", "value": f"{b1_parking['excavation']['area_m2']:.2f} m2", "provenance": "RL -3.20 m", "tone": "approx"},
        {
            "label": "East W-to-W",
            "value": f"{neighbours[0]['wall_to_wall_m']:.2f} m",
            "provenance": neighbours[0]["provenance"],
            "tone": "ok",
        },
        {
            "label": "West W-to-W",
            "value": f"{neighbours[1]['wall_to_wall_m']:.2f} m",
            "provenance": neighbours[1]["provenance"],
            "tone": "approx",
        },
    ]

    holds = []
    if is_union:
        holds = [
            "Survey, AHD datum & true north pending registered surveyor",
            f"FSR {fsr_screen:.3f} exceeds provisional {fsr_control:.3f} ({fsr_delta:+.3f})",
            f"Roof {m.top:.2f} m (+{height_delta:.2f} m) & core {core_overrun_m:.2f} m exceed {height_control_m:.2f} m control",
            b1_parking["status"],
            "East crossover (moved from west: POLE01), setback use, lift enclosure and B1 headroom pending review",
            "Dual-stair core fire engineering (>25 m effective height) pending certifier",
        ]
    if is_option:
        holds = ["Survey, AHD datum & true north pending registered surveyor", *design.get("holds", [])]
    holds = site_model_holds + holds
    building_box = {"x": float(m.x), "y": float(m.y), "width": float(m.w), "depth": float(m.depth)}
    landscape = build_landscape(fixture_id, [[float(x), float(y)] for x, y in m.vertices], building_box, b1_parking, float(m.area), court)
    holds += [f"{c['id']} {c['status']}: {c['message']}" for c in landscape["checks"] if c["status"] == "FAIL"]

    payload = {
        "fixture_id": fixture_id,
        "revision": rev,
        "status": "CONFLICT" if site_model and site_model["conflicts"] else "CONCEPT REVIEW",
        "label": label(study, read_option(study, fixture_id)[1])
        if fixture_id in discover_options(study)
        else str(profile.get("address", "")),
        "address": str(profile.get("address", "")),
        "locality": str(profile.get("locality", "")),
        "lot": str(profile.get("lot", "")),
        "compass": compass,
        "streets": streets,
        "site": {
            "vertices": [[round(float(x), 3), round(float(y), 3)] for x, y in m.vertices],
            "area_m2": round(float(m.area), 2),
            "frontage_m": site_frontage,
            "depth_m": site_depth,
            "street": str(profile.get("street", "Street")),
            "east_label": str(profile.get("east", "East")),
            "west_label": str(profile.get("west", "West")),
            "rear_label": str(profile.get("rear", "Rear")),
        },
        "building": {
            "x": round(float(m.x), 3),
            "y": round(float(m.y), 3),
            "width": round(float(m.w), 3),
            "depth": round(float(m.depth), 3),
            "core": [round(float(v), 3) for v in m.core],
            "core_area_m2": round(float(m.core_area_m2), 2),
            "roof_top_m": round(float(m.top), 3),
            "core_overrun_m": round(core_overrun_m, 3),
            "height_control_m": height_control_m,
            "fsr_screen": fsr_screen,
            "fsr_control": fsr_control,
            "gfa_screen": gfa_screen,
            "unit_count": int(m.unit_count),
            "setback_side_m": round(float(m.x), 2),
            "setback_rear_m": round(float(m.levels[0]["rear_setback_m"]), 2),
        },
        "levels": levels,
        "b1_parking": None if court else b1_parking,
        "ground_parking": court,
        "neighbours": neighbours,
        "metrics": metrics,
        "holds": holds,
        "site_model": site_model,
        "landscape": landscape,
        "assets": {
            "webodm_glb": "/api/assets/webodm.glb" if "webodm_glb" in study_assets else None,
            "sculta_glb": "/api/assets/sculta.glb" if "sculta_glb" in study_assets and not is_option else None,
        },
    }
    validate_geo_orientation(payload)
    return payload

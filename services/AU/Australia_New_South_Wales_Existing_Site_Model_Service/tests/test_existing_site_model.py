"""Existing site model: frame fit, landmark rationalisation and the output contract (no heavy extras)."""

import json
import math

import pytest
from aiyo_au_nsw_existing_site_model import CONTROL_FILE, MODEL_FILE, OUTPUT_DIR
from aiyo_au_nsw_existing_site_model.build import build_model, rationalise
from aiyo_au_nsw_existing_site_model.frame import fit_site_frame

LOT = [[0.0, 0.0], [17.2, 0.521], [17.2, 38.653], [9.655, 38.432], [0.0, 38.148]]
ROT = -17.2  # grid rotation from lot east/north to UTM
ORIGIN = (286051.9, 6262799.6)


def lot_to_utm(px, py):
    a = math.radians(ROT)
    e, n = -px, -py  # lot axes point west/south
    return ORIGIN[0] + e * math.cos(a) - n * math.sin(a), ORIGIN[1] + e * math.sin(a) + n * math.cos(a)


def control():
    return {
        "site_id": "TEST",
        "crs": {"epsg": 32756, "utm_zone": 56, "south": True},
        "lot_polygon": LOT,
        "control_points": [
            {"id": f"CP{i}", "local": p, "utm": list(lot_to_utm(*p))} for i, p in enumerate([LOT[0], LOT[1], LOT[2], LOT[4]], 1)
        ],
        "neighbours": [
            {"id": "U66", "address": "66", "side": "WEST", "probe_local": [28, 18]},
            {"id": "U60", "address": "60", "side": "EAST", "probe_local": [-12, 20]},
        ],
        "holds": ["test hold"],
    }


@pytest.fixture
def study(tmp_path):
    out = tmp_path / OUTPUT_DIR
    out.mkdir(parents=True)
    (out / CONTROL_FILE).write_text(json.dumps(control()))
    return tmp_path


def test_frame_fit_true_bearing_and_round_trip(study):
    frame, cps, _ = fit_site_frame(control(), study)
    assert frame.fit.rotation_deg == pytest.approx(ROT)
    assert max(cp["residual_m"] for cp in cps) < 1e-3
    assert frame.convergence_deg == pytest.approx(1.28, abs=0.02)
    assert frame.bearing_true_deg == pytest.approx(ROT - frame.convergence_deg)
    assert frame.to_local(*frame.to_utm(3.0, 9.0)) == pytest.approx((3.0, 9.0))
    assert frame.contains(8.6, 19.0) and not frame.contains(-1.0, 19.0) and not frame.contains(8.6, -2.0)


def test_lot_axes_point_west_and_south(study):
    frame, _, _ = fit_site_frame(control(), study)
    e0, n0 = frame.to_utm(0, 0)
    e_w, _ = frame.to_utm(17.2, 0)
    _, n_s = frame.to_utm(0, 38)
    assert e_w < e0  # +x runs toward 66 Union (west)
    assert n_s < n0  # +y runs toward the rear (south)


def test_rationalise_keeps_verge_poles_and_infers_wires(study):
    frame, _, _ = fit_site_frame(control(), study)
    box = lambda x0, y0, x1, y1: [lot_to_utm(x0, y0), lot_to_utm(x1, y1), lot_to_utm(x0, y1), lot_to_utm(x1, y0)]  # noqa: E731
    raw = {
        "primary_label": "A",
        "check_label": "B",
        "buildings": [
            {"cells_utm": box(19, 6, 40, 34), "area_m2": 500, "eave_m": 7.5, "ridge_m": 12.9},
            {"cells_utm": box(-20, 7, -4.5, 36), "area_m2": 380, "eave_m": 5.3, "ridge_m": 7.5},
        ],
        "trees": [
            {"utm": lot_to_utm(22, -1), "height_m": 6.5, "crown_r_m": 3.0},
            {"utm": lot_to_utm(8, 30), "height_m": 7.0, "crown_r_m": 3.0},
        ],
        "poles_check": [{"utm": lot_to_utm(13.9, -3.2), "top_m": 9.1, "cells": 13}],
        "poles_primary": [
            {"utm": lot_to_utm(-19.1, -2.9), "top_m": 9.0, "cells": 10},
            {"utm": lot_to_utm(16.9, -4.5), "top_m": 5.7, "cells": 8},  # ghost of the same pole
            {"utm": lot_to_utm(6, 20), "top_m": 8.0, "cells": 6},  # inside the lot
            {"utm": lot_to_utm(30, 20), "top_m": 9.0, "cells": 40},  # wall of 66
        ],
    }
    lm = rationalise(raw, control(), frame)
    assert [p["local"] for p in lm["poles"]] == [pytest.approx([13.9, -3.2], abs=0.01), pytest.approx([-19.1, -2.9], abs=0.01)]
    assert lm["poles"][0]["confidence"] == "detected"
    assert [w["span_m"] for w in lm["wires"]] == [pytest.approx(33.0, abs=0.1)]
    named = {b["id"]: b for b in lm["buildings"]}
    assert named["U66"]["side"] == "WEST" and named["U66"]["local"][0] > 17.2
    assert named["U60"]["side"] == "EAST" and named["U60"]["local"][0] < 0
    street, lot_tree = lm["trees"]
    assert street["kind"] == "street_tree" and not street["on_subject_lot"]
    assert lot_tree["on_subject_lot"] and lot_tree["status"] == "remove_with_redevelopment"


def test_build_writes_valid_contract_without_extras(study):
    m = build_model(study, pointcloud=False, ortho=False)
    assert m["frame"]["site_centre_local"] == pytest.approx([8.6, 19.3265])
    assert m["landmarks"] == {"poles": [], "trees": [], "buildings": [], "wires": []}
    assert json.loads((study / OUTPUT_DIR / MODEL_FILE).read_text())["frame"] == m["frame"]
    assert m["holds"] == ["test hold"]


def _hip_house(px, py):
    """16 x 24 m hip roof (eave 9.9, ridge 12.9, ridge at x=8, hips 6 m) with a 2 m balcony band east."""
    if -2.0 <= px < 0.0 and 0 <= py <= 24:
        return 7.2
    if not (0 <= px <= 16 and 0 <= py <= 24):
        return 0.0
    cross = 9.9 + 3.0 * (1 - abs(px - 8) / 8)
    end = 9.9 + 3.0 * min(py, 24 - py) / 6
    return min(cross, end)


def test_roof_analysis_recovers_hip_and_balcony_band():
    from aiyo_au_nsw_existing_site_model.roofs import analyse_roof

    m = analyse_roof(_hip_house, [-2.0, 0.0, 16.0, 24.0], {"main_min_m": 9.0, "roof_form": "hip", "low_kind": "balcony"})
    assert m["ridge_axis"] == "y"
    assert m["ridge_pos"] == pytest.approx(8.0, abs=0.3)
    assert m["ridge_m"] == pytest.approx(12.9, abs=0.15)
    assert m["eave_m"] == pytest.approx(10.0, abs=0.3)
    assert m["hip_inset_m"] == [pytest.approx(5.5, abs=1.0), pytest.approx(5.5, abs=1.0)]
    assert m["body_roof_box"][0] == pytest.approx(0.0, abs=0.3)
    east = [p for p in m["low_parts"] if p["face"] == "east"]
    assert len(east) == 1 and east[0]["height_m"] == pytest.approx(7.2)


def test_roof_analysis_gable_has_no_hips():
    from aiyo_au_nsw_existing_site_model.roofs import analyse_roof

    def gable(px, py):
        if 13 <= px <= 16 and 5 <= py <= 9:
            return 2.9  # porch
        if 0 <= px <= 13 and 0 <= py <= 28:
            return 5.5 + 2.0 * (1 - abs(px - 6) / 7)
        return 0.0

    m = analyse_roof(gable, [0.0, 0.0, 16.0, 28.0], {"main_min_m": 4.5, "roof_form": "gable", "low_kind": "porch", "units": 5})
    assert m["hip_inset_m"] == [0.0, 0.0] and m["units"] == 5
    assert m["ridge_pos"] == pytest.approx(6.0, abs=0.5)
    porch = [p for p in m["low_parts"] if p["kind"] == "porch"]
    assert len(porch) == 1 and porch[0]["face"] == "west"

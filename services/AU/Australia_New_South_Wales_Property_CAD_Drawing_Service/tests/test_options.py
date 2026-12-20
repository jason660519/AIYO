"""Options without a basement: ground EV court checks and the `option:<id>` viewer fixture."""

import copy
import json

import pytest
from aiyo_au_nsw_cad_drawing.catalog import render_sheet_svg
from aiyo_au_nsw_cad_drawing.ground_parking import ground_court, plan_manoeuvre
from aiyo_au_nsw_cad_drawing.model3d import build_model3d_payload
from aiyo_au_nsw_cad_drawing.options import discover_options

COURT = {
    "side": "EAST",
    "lane": [0.3, -6.0, 3.0, 32.35],
    "aisle": [0.3, 26.35, 16.6, 7.0],
    "bays": [
        {"id": "EV1", "rect": [6.15, 20.95, 2.4, 5.4], "accessible": True},
        {"id": "EV2", "rect": [8.95, 20.95, 2.4, 5.4]},
    ],
    "shared_zone": [3.75, 20.95, 2.4, 5.4],
    "columns": [[8.75, 25.4, 0.4]],
    "rooms": [{"id": "RETAIL", "label": "Retail", "use": "retail", "rect": [3.7, 5.43, 10.0, 10.07]}],
}


@pytest.fixture
def study(tmp_path):
    option = tmp_path / "03_Development_Options" / "no basement"
    option.mkdir(parents=True)
    levels = [
        {"id": "G", "use": "retail", "elevation_m": 0, "height_m": 4.0, "rear_setback_m": 10.0, "dwellings": []},
        {"id": "L1", "use": "residential", "elevation_m": 4.0, "height_m": 3.1, "rear_setback_m": 10.0, "dwellings": [["2BR", 75]]},
    ]
    (option / "params.json").write_text(
        json.dumps(
            {
                "study_id": "T",
                "site": {"area_m2": 655.4, "vertices": [[0, 0], [17.2, 0], [17.2, 38.1], [0, 38.1]]},
                "design": {
                    "x": 3.0, "y": 5.43, "width": 11.2, "core": [1.68, 10.07, 7.84, 5.36], "levels": levels,
                    "target_fsr": 2.86, "height_control_m": 31.2, "ground_parking": COURT,
                    "metrics": {"gfa_total_m2": 300.0}, "holds": ["Parking shortfall"],
                },
            }
        )
    )
    (option / "option.json").write_text(json.dumps({"option_id": "T1", "title": "Test", "parameters": "params.json"}))
    return tmp_path


def test_option_payload_has_no_basement(study):
    payload = build_model3d_payload("option:T1", study=study)
    assert payload["b1_parking"] is None
    assert [lv["id"] for lv in payload["levels"]] == ["G", "L1", "ROOF"]
    assert len(payload["ground_parking"]["bays"]) == 2
    assert payload["building"]["gfa_screen"] == 300.0
    assert "Parking shortfall" in payload["holds"]
    assert {m["label"]: m["provenance"] for m in payload["metrics"]}["FSR vs Control"] == "CONDITIONAL"


def test_option_is_listed_but_never_borrows_the_g9_sheets(study):
    assert list(discover_options(study)) == ["option:T1"]
    with pytest.raises(KeyError):
        render_sheet_svg("A-100", fixture_id="option:T1", study=study)


@pytest.mark.parametrize(
    "change",
    [
        lambda c: c["columns"].append([7.0, 22.0, 0.4]),
        lambda c: c["bays"][1].update(rect=[8.0, 20.95, 2.4, 5.4]),
        lambda c: c["bays"][1].update(rect=[8.95, 19.95, 2.4, 5.4]),
        lambda c: c["rooms"][0].update(rect=[3.0, 5.43, 10.0, 10.07]),
    ],
)
def test_ground_court_clashes_fail(change):
    spec = copy.deepcopy(COURT)
    change(spec)
    with pytest.raises(ValueError):
        ground_court(spec)


def test_ordinary_car_needs_the_wide_aisle():
    assert plan_manoeuvre(ground_court(COURT), "EV2", leaving=False)["gear_changes"] <= 4
    tight = copy.deepcopy(COURT)
    tight["aisle"][3] = 5.0
    assert plan_manoeuvre(ground_court(tight), "EV2", leaving=True) is None

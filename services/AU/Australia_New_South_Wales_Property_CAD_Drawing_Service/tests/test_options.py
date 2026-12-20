"""Options without a basement: ground EV court checks and the `option:<id>` viewer fixture."""

import copy
import json
import xml.etree.ElementTree as ET

import pytest
from aiyo_all_countries_shared.drawing import DrawingError
from aiyo_au_nsw_cad_drawing import option_sheets
from aiyo_au_nsw_cad_drawing.catalog import _option_sheets, build_catalog_payload, render_sheet_svg
from aiyo_au_nsw_cad_drawing.ground_parking import ground_court, plan_manoeuvre
from aiyo_au_nsw_cad_drawing.model3d import build_model3d_payload
from aiyo_au_nsw_cad_drawing.naming import field, option_label, sheet_filename, short_address
from aiyo_au_nsw_cad_drawing.options import discover_options, sheet_register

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
                    "holds": ["Parking shortfall"],
                    "metrics": {
                        "gfa_total_m2": 300.0, "plate_m2": 200.0, "gfa_per_res_level_m2": 170.0, "lift_overrun_m": 8.3,
                        "ground_enclosed_gross_m2": 150.0, "gfa_ground_m2": 95.0, "residential_gross_m2": 200.0, "fsr": 0.46, "gfa_headroom_m2": 1.0,
                    },
                    "parking_demand": {"provided": 2, "DCP": {"residents": 1, "visitors": 1, "retail": 1, "total": 3}},
                },
            }
        )
    )
    (option / "option.json").write_text(json.dumps({"option_id": "T1", "code": "STH-G1-NB", "title": "Test option", "parameters": "params.json"}))
    return tmp_path


def test_option_payload_has_no_basement(study):
    payload = build_model3d_payload("option:T1", study=study)
    assert payload["b1_parking"] is None
    assert [lv["id"] for lv in payload["levels"]] == ["G", "L1", "ROOF"]
    assert len(payload["ground_parking"]["bays"]) == 2
    assert payload["building"]["gfa_screen"] == 300.0
    assert "Parking shortfall" in payload["holds"]
    assert {m["label"]: m["provenance"] for m in payload["metrics"]}["FSR vs Control"] == "CONDITIONAL"


def undrawn(study):
    folder = study / "03_Development_Options" / "group" / "boarding"
    folder.mkdir(parents=True)
    (folder / "option.json").write_text(json.dumps({"option_id": "B1", "title": "Boarding", "parameters": None}))
    return "option:B1"


def test_option_without_drawings_is_empty_and_never_borrows_the_g9_sheets(study):
    empty = undrawn(study)
    assert list(discover_options(study)) == ["option:B1", "option:T1"]
    assert sheet_register(discover_options(study)[empty]) is None
    assert _option_sheets(study, empty)[0] == []
    with pytest.raises(KeyError):
        render_sheet_svg("A-100", fixture_id=empty, study=study)
    with pytest.raises(KeyError):
        build_catalog_payload(fixture_id="option:missing")


def test_option_lists_its_own_sheets_with_the_naming_rule(study, monkeypatch):
    monkeypatch.setattr(option_sheets, "plan_manoeuvre", lambda *a: {"poses": [[4.0, 28.0, 0.0]], "gear_changes": 2})
    out = option_sheets.write_option_sheets(study, "T1", "R01")
    rows, rev, _ = _option_sheets(study, "option:T1")
    assert [r["sheet_id"] for r in rows] == [s[0] for s in option_sheets.SHEETS] and rev == "R01"
    place = field(study.name)
    for row in rows:
        svg, name = render_sheet_svg(row["sheet_id"], fixture_id="option:T1", study=study)
        ET.fromstring(svg)
        assert name.startswith(f"{place}_STH-G1-NB_{row['sheet_id']}_") and name.endswith("_R01.svg")
        assert "STH-G1-NB" in svg and row["sheet_id"] in svg and study.name in svg
    assert (out / "sheet_register.json").is_file()
    with pytest.raises(DrawingError):
        option_sheets.write_option_sheets(study, "T1", "R01")


def test_naming_rule():
    profile = {"address": "64 Union Road", "locality": "Penrith NSW 2750"}
    assert short_address(profile) == short_address({"address": "64 Union Road, Penrith NSW 2750"}) == "64 Union Rd, Penrith"
    assert option_label(profile, "STH-G8-NB", "Shop top housing G+8") == "64 Union Rd, Penrith · STH-G8-NB · Shop top housing G+8"
    assert (
        sheet_filename(profile, "STH-G8-NB", "A-100", "Ground Floor & Site Plan", "R01")
        == "64-Union-Rd-Penrith_STH-G8-NB_A-100_Ground-Floor-and-Site-Plan_R01.svg"
    )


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

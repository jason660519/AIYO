"""Regression cases for the Union Road drawing and viewer frame."""

import xml.etree.ElementTree as ET
from itertools import pairwise
from math import cos, radians, sin

import pytest
from aiyo_au_nsw_cad_drawing.catalog import get_fixture_context, render_sheet_svg
from aiyo_au_nsw_cad_drawing.model3d import build_model3d_payload
from aiyo_au_nsw_cad_drawing.parking import check_boundary, transfer_deck, validate_deck
from aiyo_au_nsw_cad_drawing.site_frame import DECEMBER, JUNE, rear_sun_hours, shadow_offset, sun_path


@pytest.fixture
def model():
    return get_fixture_context("sample_g9").model


@pytest.mark.parametrize("hour,sign", [(9, 1), (12, 0), (15, -1)])
def test_plan_shadow_matches_geographic_sun(model, hour, sign):
    north = build_model3d_payload()["compass"]
    assert north["approx_bearing_deg"] == -18
    east, up, south = north["solar_vectors"][(hour - 9) * 4]
    assert (east > 0) - (east < 0) == sign
    assert south < 0 < up
    dx, dy = shadow_offset(model, hour)
    assert dy < 0
    a = radians(north["approx_bearing_deg"])
    assert dx * cos(a) + dy * sin(a) == pytest.approx(model.top * east / up)
    assert dy * cos(a) - dx * sin(a) == pytest.approx(model.top * south / up)


def test_east_approach_inside_title(model):
    """Driveway on the 60 Union side; POLE01 blocks the old west entry."""
    b = transfer_deck(model)
    drive = b["ground_driveway"]
    assert drive["side"] == "EAST" and drive["x"] + drive["w"] < 8.6
    assert {x for x, y in drive["entry_path"]} == {b["car_lift"]["cx"]}
    assert drive["x"] + drive["w"] / 2 == pytest.approx(b["car_lift"]["cx"])
    assert drive["side_gaps_m"] == {"paving": 2.15, "car": 2.6, "jamb": 1.525}
    lift = b["car_lift"]
    assert (lift["w"], lift["d"]) == (3.45, 6.26)
    assert drive["entry_path"][-1] == [lift["cx"], lift["cy"]]
    assert b["elevation_m"] == -3.2
    p05 = b["options"]["option_a_18"]["bays"][4]
    assert (p05["id"], p05["w"], p05["d"]) == ("P05", 1.85, 4.8)
    assert p05["x"] - b["jambs"][0]["x"] - b["jambs"][0]["w"] == pytest.approx(0.4)
    drive["x"] -= 2.16
    with pytest.raises(ValueError, match="East boundary"):
        check_boundary(b, model.vertices)


def test_sloping_frontage(model):
    deck = transfer_deck(model)
    deck["ground_driveway"]["apron"]["y"] = 0.05  # frontage line is ~0.07 m here
    with pytest.raises(ValueError, match="frontage"):
        check_boundary(deck, model.vertices)


@pytest.mark.parametrize("key,count", [("option_b_15", 15), ("option_a_18", 18)])
def test_all_routes_fixed_heading(model, key, count):
    deck = transfer_deck(model)
    bays = deck["options"][key]["bays"]
    assert len(bays) == count
    for bay in bays:
        path = bay["path"]
        assert path[0] == deck["ground_driveway"]["entry_path"][-1]
        assert path[-1] == [bay["cx"], bay["cy"]]
        for (x, y), (u, v) in pairwise(path):
            assert (x == u) != (y == v)
    bays[0]["path"].insert(1, [14.2, 8.9])
    with pytest.raises(ValueError, match="Blocked route"):
        validate_deck(deck)


def test_presented_layout_has_no_jog_after_the_lift(model):
    """The 15-bay layout shown to clients: every move is a long straight or one deliberate slide."""
    deck = transfer_deck(model)
    lift_x = deck["car_lift"]["cx"]
    option = deck["options"]["option_b_15"]
    spine = next(a for a in option["aisles"] if a["id"] == "spine")
    assert spine["center_x"] == lift_x
    for bay in option["bays"]:
        path = bay["path"]
        assert path[1][0] == lift_x
        for a, b in pairwise(path):
            if a[1] == b[1]:
                assert abs(a[0] - b[0]) >= bay["w"]
        for a, b, c in zip(path, path[1:], path[2:]):
            assert not (a[0] == b[0] == c[0] or a[1] == b[1] == c[1])


def test_column_and_lift_clashes_fail_closed(model):
    deck = transfer_deck(model)
    deck["columns"][0].update(x=14.75, y=8)
    with pytest.raises(ValueError, match="static clash"):
        validate_deck(deck)
    deck = transfer_deck(model)
    deck["options"]["option_b_15"]["bays"][3]["x"] = 3.2
    with pytest.raises(ValueError, match="static clash"):
        validate_deck(deck)


def test_both_drawings_include_full_layout_and_holds():
    for sheet in ("A-151", "A-152"):
        svg, _ = render_sheet_svg(sheet, "sample_g9")
        bay_ids = [
            node.text
            for node in ET.fromstring(svg).findall(".//{*}text")
            if float(node.get("y", "0")) < 381
        ]
        assert bay_ids.count("P05") == 2 and bay_ids.count("P18") == 1
        assert "STRUCTURAL HOLD" in svg and "ZERO COLUMN" not in svg
        assert "UNION ROAD" in svg


def test_ground_side_shift_rejected(model):
    deck = transfer_deck(model)
    deck["ground_driveway"]["entry_path"][1][0] += 0.2
    with pytest.raises(ValueError, match="straight"):
        validate_deck(deck)


def test_a308_handover_label_follows_the_driveway_side(model):
    side = transfer_deck(model)["ground_driveway"]["side"]
    svg, _ = render_sheet_svg("A-308", "sample_g9")
    other = "WEST" if side == "EAST" else "EAST"
    assert f"{side} HANDOVER" in svg
    assert f"{other} HANDOVER" not in svg


def test_rear_faces_south_and_gets_no_winter_sun(model):
    """Pitfall P27: the sheets called the rear north-facing and promised it direct sun."""
    assert rear_sun_hours(model) == 0
    noon = sun_path(model, JUNE)
    assert all(y > 0 for _, y in noon[len(noon) // 2 - 12 : len(noon) // 2 + 13])  # winter sun is on the street side
    assert min(y for _, y in sun_path(model, DECEMBER)) < 0  # the summer sun rises and sets behind the rear
    model.source["site_frame"] = {"bearing_true_deg": 180.0}
    assert rear_sun_hours(model) == 6


def test_no_sheet_calls_the_rear_north_or_the_front_south():
    import re

    from aiyo_au_nsw_cad_drawing.catalog import build_catalog_payload

    wrong = re.compile(
        r"(rear|POS)[^.;:]{0,25}\(?north|north(ern)?[ )-]+(rear|POS|neighbour|balcony|solar)|front[^.;:]{0,15}\(?south|south[ )-]+(front|street)",
        re.IGNORECASE,
    )
    for sheet in build_catalog_payload()["sheets"]:
        svg = render_sheet_svg(sheet["sheet_id"])[0]
        for text in re.findall(r"<text[^>]*>([^<]*)</text>", svg):
            if "Earlier rear-north" not in text and "REAR SOUTH vs FRONT NORTH" not in text:
                assert not wrong.search(text), (sheet["sheet_id"], text)

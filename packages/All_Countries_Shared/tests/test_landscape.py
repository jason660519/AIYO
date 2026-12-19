import math

import pytest
from aiyo_all_countries_shared.landscape import PLANT_FORMS, LayoutInput, Rect, auto_layout

LOT = [[0, 0], [20, 0], [20, 40], [0, 40]]
BUILDING = Rect(3, 6, 14, 24)


def _layout(**kw):
    return auto_layout(LayoutInput(lot=LOT, building=BUILDING, **kw))


def _zone(layout, kind):
    return next((z for z in layout["zones"] if z["kind"] == kind), {"area_m2": 0.0, "rects": []})


def test_zones_cover_the_lot_and_basement_is_not_deep_soil():
    lay = _layout(structure_below=[Rect(1, 5, 18, 28)])
    assert lay["site_area_m2"] == pytest.approx(800, abs=1)
    over_slab = _zone(lay, "planter_on_slab")
    assert over_slab["area_m2"] > 0
    for x, y, w, d in _zone(lay, "deep_soil")["rects"]:
        assert y + d <= 5 + 1e-6 or y >= 33 - 1e-6  # front or rear of the basement only


def test_trees_sit_inside_their_own_soil_square_clear_of_the_building():
    lay = _layout(structure_below=[Rect(1, 5, 18, 28)], tree_clearance_m=1.0)
    trees = [p for p in lay["plants"] if p["category"] == "tree"]
    assert trees
    for t in trees:
        x, y = t["local"]
        half = PLANT_FORMS[t["form"]]["soil_side_m"] / 2
        assert half <= x <= 20 - half and (half <= y <= 5 - half or 33 + half <= y <= 40 - half)
    for a in trees:
        for b in trees:
            if a is not b:
                assert math.dist(a["local"], b["local"]) >= PLANT_FORMS[a["form"]]["soil_side_m"] - 1e-6


def test_narrow_soil_is_a_planting_strip_not_deep_soil():
    lay = _layout(structure_below=[Rect(0, 2, 20, 36)], deep_soil_min_dim_m=3.0)
    assert _zone(lay, "deep_soil")["area_m2"] == 0
    assert _zone(lay, "planting_strip")["area_m2"] == pytest.approx(2 * 20 * 2, abs=1)
    assert not [p for p in lay["plants"] if p["category"] == "tree"]


def test_hardscape_is_carved_out():
    lay = _layout(hardscape=[Rect(2, 0, 3, 6, "driveway"), Rect(12, 0, 1.8, 6, "path")])
    assert _zone(lay, "driveway")["area_m2"] == pytest.approx(18, abs=0.5)
    assert _zone(lay, "hardscape")["area_m2"] == pytest.approx(10.8, abs=0.5)

from aiyo_au_nsw_shared.functions.landscape_controls import adg_deep_soil_min_dim, check_landscape


def test_adg_deep_soil_min_dimension_by_site_area():
    assert adg_deep_soil_min_dim(600) == 0.0
    assert adg_deep_soil_min_dim(655.9) == 3.0
    assert adg_deep_soil_min_dim(2000) == 6.0


def test_deep_soil_percentage_pass_and_fail():
    layout = {"site_area_m2": 656.0, "deep_soil_min_dim_m": 3.0, "plants": [], "zones": [{"kind": "deep_soil", "area_m2": 46.0}]}
    assert check_landscape(layout)[0]["status"] == "PASS"
    layout["zones"][0]["area_m2"] = 45.0
    first = check_landscape(layout)[0]
    assert first["status"] == "FAIL" and "6.9%" in first["message"]

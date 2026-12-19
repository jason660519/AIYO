"""CAD service reads the Existing Site Model contract: shared north and driveway-pole conflicts."""

from aiyo_au_nsw_cad_drawing.catalog import get_fixture_context
from aiyo_au_nsw_cad_drawing.model3d import _site_model_payload
from aiyo_au_nsw_cad_drawing.parking import union_parking
from aiyo_au_nsw_cad_drawing.site_frame import site_rotation


def _site_model(poles, lot):
    return {
        "local_frame": {"lot_polygon": lot},
        "frame": {"site_bearing_true_deg": -18.46, "rms_m": 0.27, "grid_convergence_deg": 1.28},
        "crs": {"epsg": 32756},
        "control_points": [],
        "landmarks": {"poles": poles, "trees": [], "buildings": [], "wires": []},
        "orthophoto_tile": {"file": "t.jpg", "bounds_utm": [0, 0, 1, 1]},
        "holds": [],
    }


def test_pole_in_front_of_driveway_is_a_hold():
    model = get_fixture_context("sample_g9").model
    deck = union_parking(model)
    drive = deck["ground_driveway"]
    centre = drive["x"] + drive["w"] / 2
    poles = [
        {"id": "POLE01", "local": [centre + 0.26, -3.2]},
        {"id": "POLE02", "local": [-19.1, -2.9]},
        {"id": "POLE04", "local": [centre, -21.4]},  # far side of Union Rd
    ]
    payload, holds = _site_model_payload(_site_model(poles, model.vertices), model.vertices, deck)
    assert payload["orthophoto"]["url"] == "/api/assets/ortho.jpg"
    assert len(holds) == 1 and holds[0].startswith("POLE01") and "0.26 m" in holds[0]


def test_lot_polygon_drift_is_reported():
    model = get_fixture_context("sample_g9").model
    moved = [[x + 0.2, y] for x, y in model.vertices]
    _, holds = _site_model_payload(_site_model([], moved), model.vertices, union_parking(model))
    assert holds and "Lot polygon differs" in holds[0]


def test_fitted_bearing_drives_site_rotation():
    model = get_fixture_context("sample_g9").model
    assert site_rotation(model) == -18.0
    model.source["site_frame"] = {"bearing_true_deg": -18.4625}
    assert site_rotation(model) == -18.4625

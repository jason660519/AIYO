"""Georeferencing primitives: UTM inverse, convergence sign, rigid fit and GeoTIFF tags."""

import math
import struct

import pytest
from aiyo_all_countries_shared.georeference import (
    fit_rigid_2d,
    grid_convergence_deg,
    read_geotiff_transform,
    read_webodm_georef,
    utm_to_wgs84,
)


def test_utm_inverse_on_central_meridian_and_equator():
    lat, lon = utm_to_wgs84(500_000.0, 10_000_000.0, 56, south=True)
    assert lat == pytest.approx(0.0, abs=1e-9)
    assert lon == pytest.approx(153.0, abs=1e-9)
    lat, lon = utm_to_wgs84(500_000.0, 6_262_783.9, 56, south=True)
    assert lon == pytest.approx(153.0, abs=1e-9)
    assert -34.0 < lat < -33.5


def test_convergence_sign_south_west_of_central_meridian():
    # Penrith lies west of 153E in the southern hemisphere: grid north is east of true north.
    assert grid_convergence_deg(-33.75, 150.69, 56) == pytest.approx(1.284, abs=0.01)
    assert grid_convergence_deg(-33.75, 153.0, 56) == pytest.approx(0.0, abs=1e-9)
    assert grid_convergence_deg(-33.75, 154.0, 56) < 0


def test_rigid_fit_recovers_rotation_and_translation():
    local = [(0, 0), (17.2, 0.5), (17.2, 38.6), (0, 38.1)]
    a = math.radians(-17.0)
    world = [(1000 + x * math.cos(a) - y * math.sin(a), 2000 + x * math.sin(a) + y * math.cos(a)) for x, y in local]
    fit = fit_rigid_2d(local, world)
    assert fit.rotation_deg == pytest.approx(-17.0)
    assert fit.translation == pytest.approx((1000, 2000))
    assert max(fit.residuals_m) < 1e-6
    assert fit.invert(*fit.apply(3.0, 4.0)) == pytest.approx((3.0, 4.0))


def test_rigid_fit_exposes_a_mirrored_frame():
    local = [(0, 0), (10, 0), (10, 30), (0, 30)]
    mirrored = [(-x, y) for x, y in local]
    assert fit_rigid_2d(local, mirrored).rms_m > 3


def _tiny_geotiff(path, origin=(285934.6, 6262903.2), scale=(0.05, 0.05)):
    tags = [
        (256, 3, 1, struct.pack("<HH", 40, 0)),
        (257, 3, 1, struct.pack("<HH", 30, 0)),
        (33550, 12, 3, None, struct.pack("<3d", scale[0], scale[1], 0.0)),
        (33922, 12, 6, None, struct.pack("<6d", 0, 0, 0, origin[0], origin[1], 0)),
    ]
    head = struct.pack("<2sHI", b"II", 42, 8)
    ifd_size = 2 + 12 * len(tags) + 4
    data_at = 8 + ifd_size
    entries, blob = b"", b""
    for tag in tags:
        if tag[3] is not None:
            entries += struct.pack("<HHI4s", tag[0], tag[1], tag[2], tag[3])
        else:
            entries += struct.pack("<HHII", tag[0], tag[1], tag[2], data_at + len(blob))
            blob += tag[4]
    path.write_bytes(head + struct.pack("<H", len(tags)) + entries + b"\0\0\0\0" + blob)


def test_geotiff_tags_without_pixel_decoding(tmp_path):
    tif = tmp_path / "ortho.tif"
    _tiny_geotiff(tif)
    gt = read_geotiff_transform(tif)
    assert (gt.width, gt.height) == (40, 30)
    assert gt.pixel_to_map(0, 0) == pytest.approx((285934.6, 6262903.2))
    assert gt.pixel_to_map(10, 20) == pytest.approx((285935.1, 6262902.2))
    assert gt.map_to_pixel(*gt.pixel_to_map(7, 9)) == pytest.approx((7, 9))


def test_webodm_offset(tmp_path):
    f = tmp_path / "odm_georeferencing_model_geo.txt"
    f.write_text("WGS84 UTM 56S\n286034 6262772\n")
    g = read_webodm_georef(f)
    assert (g.utm_zone, g.south, g.offset_e, g.offset_n) == (56, True, 286034.0, 6262772.0)


@pytest.mark.parametrize(
    ("text", "want"),
    [
        ("Lot 11 DP880723", "11//DP880723"),
        ("11/-/DP880723", "11//DP880723"),
        ("CP/-/SP21164", "//SP21164"),
        ("Lot P DP152527", "P//DP152527"),
        ("P//DP152527", "P//DP152527"),
        ("1/2/DP758000", "1/2/DP758000"),
    ],
)
def test_normalise_lot_id(text, want):
    from aiyo_all_countries_shared.georeference.cadastre import normalise_lot_id

    assert normalise_lot_id(text) == want


def test_lot_at_parses_arcgis_and_passes_out_crs():
    from aiyo_all_countries_shared.georeference.cadastre import lot_at

    seen = []

    def fetch(url):
        seen.append(url)
        return {"features": [{"attributes": {"lotidstring": "P//DP152527"}, "geometry": {"rings": [[[1, 2], [3, 4], [5, 6], [1, 2]]]}}]}

    lot = lot_at(-33.75, 150.69, out_epsg=32756, fetch=fetch)
    assert lot.lot_id == "P//DP152527" and lot.plan == "DP152527"
    assert lot.polygon[1] == (3.0, 4.0) and lot.epsg == 32756
    assert "outSR=32756" in seen[0] and "geometry=150.69%2C-33.75" in seen[0]
    assert lot_at(0, 0, fetch=lambda url: {"features": []}) is None


def test_development_option_rejects_lot_in_context_and_amalgamate():
    from aiyo_all_countries_shared.georeference import validate_development_option

    opt = {
        "schema": "aiyo.development_option",
        "version": "1.0.0",
        "option_id": "JV_A",
        "title": "Joint venture with 60",
        "kind": "joint_venture",
        "parameters": None,
        "context": ["U66"],
        "amalgamate": ["U60"],
    }
    validate_development_option(opt)
    with pytest.raises(ValueError, match="U60"):
        validate_development_option({**opt, "context": ["U66", "U60"]})

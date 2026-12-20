"""Tests for the Web Sheet Catalog controller and PR visual diff CI script."""

from __future__ import annotations

import io
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pytest

from aiyo_au_nsw_cad_drawing.catalog import (
    build_bundle_zip,
    build_catalog_payload,
    find_static_dir,
    render_sheet_svg,
)
from aiyo_au_nsw_cad_drawing.model3d import build_model3d_payload, resolve_study_assets

REPO_ROOT = Path(__file__).resolve().parents[4]
VISUAL_DIFF_SCRIPT = REPO_ROOT / "scripts" / "ci" / "drawing_visual_diff.py"


def test_catalog_payload_lists_79_sheets_and_both_fixtures() -> None:
    payload = build_catalog_payload()
    assert payload["count"] == 79
    assert len(payload["sheets"]) == 79

    fixture_ids = [fx["id"] for fx in payload["fixtures"]]
    assert "sample_g9" in fixture_ids
    assert "generic_g5" in fixture_ids

    for sheet in payload["sheets"]:
        assert sheet["sheet_id"]
        assert sheet["title_en"]
        assert "title_zh" not in sheet  # deliverables are in English
        assert sheet["category"] in payload["categories"]
        assert sheet["filename"].endswith(".svg")


def test_static_frontend_assets_exist() -> None:
    static_dir = find_static_dir()
    for name in ("index.html", "styles.css", "app.js", "viewer3d.html", "viewer3d.css", "viewer3d.js", "film.html", "film.js"):
        assert (static_dir / name).is_file()
    three_root = static_dir.parent / "node_modules" / "three"
    assert (three_root / "build" / "three.module.js").is_file()
    assert (three_root / "examples" / "jsm" / "loaders" / "DRACOLoader.js").is_file()
    assert (three_root / "examples" / "jsm" / "libs" / "draco" / "gltf" / "draco_decoder.wasm").is_file()


def test_parking_views_hide_the_orthophoto() -> None:
    viewer = (find_static_dir() / "viewer3d.js").read_text(encoding="utf-8")
    line = next(row for row in viewer.splitlines() if "geoAnchor.visible =" in row)
    assert "!parkingView()" in line


def test_presentation_film_is_clean_and_anonymous() -> None:
    static_dir = find_static_dir()
    film = (static_dir / "film.js").read_text(encoding="utf-8")
    page = (static_dir / "film.html").read_text(encoding="utf-8")
    assert "model3d?fixture=sample_g9" in film
    for word in ("existing_site.js", "webodm", "GLTFLoader", "TextureLoader", "Union", "Penrith"):
        assert word not in film + page


def test_model3d_geo_orientation_and_neighbours() -> None:
    g9 = build_model3d_payload("sample_g9")
    frontage = g9["site"]["frontage_m"]
    depth = g9["site"]["depth_m"]
    cx = frontage / 2.0
    cy = depth / 2.0

    def to_world(px: float, py: float) -> tuple[float, float]:
        return (-(px - cx), py - cy)

    east_nb = next(n for n in g9["neighbours"] if n["side"] == "EAST")
    west_nb = next(n for n in g9["neighbours"] if n["side"] == "WEST")
    assert "60 Union" in east_nb["label"]
    assert "Townhouses" in east_nb["built_form"]
    assert east_nb["units"] == 5
    assert east_nb["x"] < 0
    east_wx, _ = to_world(east_nb["x"] + east_nb["w"] / 2.0, east_nb["y"] + east_nb["d"] / 2.0)
    assert east_wx > 0

    assert "66 Union" in west_nb["label"]
    assert "Apartments" in west_nb["built_form"]
    assert west_nb["x"] > frontage
    west_wx, _ = to_world(west_nb["x"] + west_nb["w"] / 2.0, west_nb["y"] + west_nb["d"] / 2.0)
    assert west_wx < 0

    streets = {s["id"]: s for s in g9["streets"]}
    _, union_wz = to_world(streets["union_road"]["x"] + streets["union_road"]["w"] / 2.0, streets["union_road"]["y"] + streets["union_road"]["d"] / 2.0)
    _, vista_wz = to_world(streets["vista_street"]["x"] + streets["vista_street"]["w"] / 2.0, streets["vista_street"]["y"] + streets["vista_street"]["d"] / 2.0)
    worth_wx, _ = to_world(streets["worth_street"]["x"] + streets["worth_street"]["w"] / 2.0, streets["worth_street"]["y"] + streets["worth_street"]["d"] / 2.0)
    assert union_wz < 0
    assert vista_wz > 0
    assert worth_wx > 0

    # Right-handed street-view check: standing on Union Rd (-Z) looking South (+Z), Up = (+Y)
    # forward x up = (0, 0, 1) x (0, 1, 0) = (-1, 0, 0) = West (66 Union) on Right; East (60 Union) on Left.
    fwd = (0, 0, 1)
    up = (0, 1, 0)
    right = (
        fwd[1] * up[2] - fwd[2] * up[1],
        fwd[2] * up[0] - fwd[0] * up[2],
        fwd[0] * up[1] - fwd[1] * up[0],
    )
    assert right == (-1, 0, 0)


def test_model3d_payload_sample_g9_and_generic_g5() -> None:
    g9 = build_model3d_payload("sample_g9")
    assert g9["status"] == "CONCEPT REVIEW"
    assert g9["building"]["roof_top_m"] == 31.15
    assert g9["b1_parking"]["options"]["option_b_15"]["count"] == 15
    assert g9["b1_parking"]["options"]["option_a_18"]["count"] == 18
    assert len(g9["neighbours"]) == 2
    assert len(g9["metrics"]) >= 8
    assert len(g9["holds"]) >= 3
    level_ids = [lv["id"] for lv in g9["levels"]]
    assert level_ids[0] == "B1" and level_ids[-1] == "ROOF"

    l8 = next(lv for lv in g9["levels"] if lv["id"] == "L8")
    l9 = next(lv for lv in g9["levels"] if lv["id"] == "L9")
    assert l8["front_setback_delta_m"] == 1.45
    assert l9["front_setback_delta_m"] == 2.60

    g5 = build_model3d_payload("generic_g5")
    assert g5["building"]["unit_count"] == 10
    assert g5["levels"][0]["id"] == "B1"
    assert g5["levels"][-1]["id"] == "ROOF"
    assert len(g5["neighbours"]) == 2


def test_resolve_study_assets_supports_4_layer_workspace(tmp_path: Path) -> None:
    pc_path = tmp_path / "02_Site_Intelligence/local_pointcloud_analysis/site_geometry_pointcloud.json"
    glb_path = (
        tmp_path
        / "01_User_Input/02_Survey_and_PointCloud/WebODM 9-19-2018-all/odm_texturing/odm_textured_model_geo.glb"
    )
    sculta_path = (
        tmp_path
        / "03_Development_Options/Option_G9_Apartment/02_Local_3D_Models/Sculta/APT_9S_Sculta_Massing_R01.glb"
    )
    for p, content in ((pc_path, "{}"), (glb_path, "glb"), (sculta_path, "sculta")):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    found = resolve_study_assets(tmp_path)
    assert found["pointcloud_json"] == pc_path.resolve()
    assert found["webodm_glb"] == glb_path.resolve()
    assert found["sculta_glb"] == sculta_path.resolve()


def test_render_sheet_svg_sample_and_generic_fixture() -> None:
    svg_site, fname_site = render_sheet_svg("A-040", "sample_g9")
    root_site = ET.fromstring(svg_site)
    assert root_site.attrib["viewBox"] == "0 0 841 594"
    assert fname_site == "64-Union-Rd-Sample-Fixture-Penrith_DEMO-G9_A-040_Proposed-Site-Plan-and-Setbacks_R00.svg"
    assert "CONCEPT REVIEW" in svg_site

    svg_g5, fname_g5 = render_sheet_svg("A-151", "generic_g5")
    root_g5 = ET.fromstring(svg_g5)
    assert root_g5.attrib["viewBox"] == "0 0 841 594"
    assert "_DEMO-G5_A-151_" in fname_g5 and fname_g5.endswith(".svg")


def test_render_sheet_svg_unknown_sheet_raises_key_error() -> None:
    with pytest.raises(KeyError):
        render_sheet_svg("Z-999", "sample_g9")


def test_build_bundle_zip_contains_svgs_and_register() -> None:
    data = build_bundle_zip(["A-040", "A-151"], fixture_id="sample_g9")
    with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
        names = zf.namelist()
        assert any("_A-040_" in n and n.endswith(".svg") for n in names)
        assert any("_A-151_" in n and n.endswith(".svg") for n in names)
        assert "sheet_register.json" in names
        reg = json.loads(zf.read("sheet_register.json").decode("utf-8"))
        assert reg["count"] == 2
        assert reg["fixture"] == "sample_g9"


def test_build_bundle_zip_empty_raises_value_error() -> None:
    with pytest.raises(ValueError):
        build_bundle_zip([], fixture_id="sample_g9")


def test_all_79_sheets_render_on_generic_g5_fixture() -> None:
    payload = build_catalog_payload()
    failures: list[str] = []
    for sheet in payload["sheets"]:
        sid = sheet["sheet_id"]
        try:
            svg_text, _ = render_sheet_svg(sid, fixture_id="generic_g5")
            ET.fromstring(svg_text)
        except Exception as exc:
            failures.append(f"{sid}: {exc}")
    assert failures == []


def test_visual_diff_script_generates_reports(tmp_path: Path) -> None:
    out_dir = tmp_path / "vd"
    proc = subprocess.run(
        [
            sys.executable,
            str(VISUAL_DIFF_SCRIPT),
            "--sheets",
            "A-040,A-151",
            "--out",
            str(out_dir),
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    summary_path = out_dir / "summary.json"
    md_path = out_dir / "pr_summary.md"
    html_path = out_dir / "visual_diff_report.html"
    assert summary_path.is_file() and summary_path.stat().st_size > 0
    assert md_path.is_file() and "A-040" in md_path.read_text(encoding="utf-8")
    assert html_path.is_file() and "<svg" in html_path.read_text(encoding="utf-8")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert summary["total"] == 2
    assert summary["errors"] == 0

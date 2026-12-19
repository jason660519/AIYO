import json
from dataclasses import asdict
from importlib.resources import files

import pytest
from aiyo_all_countries_shared.drawing import DrawingError, Publication, Viewport
from aiyo_all_countries_shared.drawing.doubles import OfflinePublisher
from aiyo_au_nsw_cad_drawing.check import check_refs
from aiyo_au_nsw_cad_drawing.model import Stack
from aiyo_au_nsw_cad_drawing.paper import Page
from aiyo_au_nsw_cad_drawing.run import digest, issue_blocks
from aiyo_au_nsw_shared.functions.open_pdf_studio import Studio
from aiyo_au_shared.as1100 import ENCODE, TERMS, plan_level
from jsonschema import ValidationError, validate


def test_isolated(tmp_path, monkeypatch):
    a = tmp_path / "original.pdf"
    a.write_bytes(b"fake")
    b = tmp_path / "review.pdf"
    assert OfflinePublisher().publish(a, b) == Publication(1, "offline", ())
    with pytest.raises(DrawingError):
        Studio().publish(a, b)

    def fail(*args, **kwargs):
        raise OSError("offline")

    monkeypatch.setattr("aiyo_au_nsw_shared.functions.open_pdf_studio.urlopen", fail)
    with pytest.raises(DrawingError):
        Studio().inspect(a)


def test_studio_contract(tmp_path, monkeypatch):
    s = Studio()
    source = tmp_path / "test.pdf"
    tabs = []

    def call(name, **args):
        if name == "list_tabs":
            return {"tabs": tabs}
        if name == "open_pdf":
            tabs.append(
                {"index": 0, "filePath": str(source), "modified": False, "active": True}
            )
        if name == "close_tab":
            tabs.clear()
        if name == "print_to_pdf":
            assert args["scaling"] == "actual" and args["paper"] == "page"
            return {
                "uniform": True,
                "scale_percent": 100,
                "warnings": [],
                "pages": 3,
                "vendor_only": 11,
            }

    monkeypatch.setattr(s, "_call", call)
    assert set(asdict(s.publish(source, tmp_path / "out.pdf"))) == {
        "pages",
        "provenance",
        "warnings",
    }
    assert not tabs


def test_gate(tmp_path):
    p = tmp_path / "p"
    p.write_text("a")
    report = {"holds": [], "register": {"input_sha256": digest(p)}}
    assert len(issue_blocks(report, p)) == 2
    p.write_text("b")
    assert "Stale inputs" in issue_blocks(report, p)


def test_register():
    schema = json.loads(
        files("aiyo_all_countries_shared.drawing")
        .joinpath("schemas", "register.v1.json")
        .read_text()
    )
    r = {
        "version": "1.0.0",
        "revision": "R01",
        "input_sha256": "e" * 64,
        "sheets": [asdict(Viewport("A-101", "Plan", 100))],
    }
    validate(r, schema)
    r["sheets"][0]["tab_id"] = 1
    with pytest.raises(ValidationError):
        validate(r, schema)


def test_refs():
    p = Page("000", "Study", 100, "R01")
    assert check_refs([p]) == ["A-000"]
    with pytest.raises(DrawingError):
        check_refs([p, p])
    p.ref(1, 1, "S1", "301")
    with pytest.raises(DrawingError):
        check_refs([p])


def test_level_and_terms():
    assert plan_level(1.234) == "+1.235"
    assert all(ENCODE[v[0].casefold()] == k for k, v in TERMS.items())


def test_stack():
    levels = [
        {
            "id": "G",
            "height_m": 3,
            "elevation_m": 0,
            "rear_setback_m": 6,
            "dwellings": [],
        },
        {
            "id": "L1",
            "height_m": 3,
            "elevation_m": 3,
            "rear_setback_m": 6,
            "dwellings": [["1BR", 55]],
        },
    ]
    src = {
        "site": {"vertices": [[0, 0], [10, 0], [10, 30], [0, 30]], "area_m2": 300},
        "design": {"x": 1, "y": 4, "width": 8, "core": [1, 2, 3, 4], "levels": levels},
    }
    m = Stack(src)
    assert m.top == 6 and m.mix == {"1BR": 1} and m.plate == 160
    assert m.gfa == pytest.approx(7.6 * 19.6 - 12)
    levels[-1]["elevation_m"] = 1
    with pytest.raises(DrawingError):
        Stack(src)


def test_bound_pages(tmp_path):
    from aiyo_au_nsw_cad_drawing.check import PT, bind
    from pypdf import PdfReader, PdfWriter

    src = tmp_path / "source.pdf"
    target = tmp_path / "out.pdf"
    writer = PdfWriter()
    for _ in range(2):
        writer.add_blank_page(width=841 * PT, height=594 * PT)
    writer.write(src)
    pages = [Page("000", "Index", None, "R01"), Page("301", "Sections", 100, "R01")]
    pages[0].ref(50, 60, "S1", "301")
    bind(src, pages, target)
    doc = PdfReader(target)
    assert len(doc.outline) == 2
    assert (
        doc.pages[0].annotations[1].get_object()["/Dest"][0]
        == doc.pages[1].indirect_reference
    )
    assert (
        doc.pages[1].annotations[0].get_object()["/Dest"][0]
        == doc.pages[0].indirect_reference
    )


def test_template_screen():
    from xml.etree.ElementTree import fromstring

    from aiyo_au_nsw_cad_drawing.sheets import build

    mix = (
        [[]]
        + [[["1BR", 55], ["2BR", 75]]] * 4
        + [[["2BR", 75], ["3BR", 95]]] * 4
        + [[["2BR", 75], ["2BR", 75]]]
    )
    levels = [
        {
            "id": "G" if not i else f"L{i}",
            "height_m": 3.15 if i else 2.8,
            "elevation_m": 2.8 + (i - 1) * 3.15 if i else 0,
            "rear_setback_m": 6,
            "dwellings": units,
        }
        for i, units in enumerate(mix)
    ]
    m = Stack(
        {
            "study_id": "APT_9S",
            "length_unit": "m",
            "revision": "R01",
            "site": {
                "area_m2": 655.9,
                "vertices": [[0, 0], [17.2, 0], [17.2, 38.148], [0, 38.148]],
            },
            "design": {
                "x": 3,
                "y": 5.43,
                "width": 11.2,
                "core": [1.68, 10.68, 7.84, 5.36],
                "levels": levels,
            },
        },
        {
            "street": "Test",
            "locality": "NSW",
            "address": "Example",
            "lot": "Example",
            "east": "E",
            "west": "W",
            "rear": "Other",
            "historical": [],
            "preview_top": 32.15,
        },
    )
    pages = build(m, "R01")
    assert len(check_refs(pages)) == 15
    for page in pages:
        fromstring("".join(page.parts) + "</svg>")
    assert m.gfa == pytest.approx(2179.908)
    assert m.mix.total() == 18
    m.w += 1
    with pytest.raises(DrawingError):
        build(m, "R02")


def test_full79_register(tmp_path):
    from xml.etree.ElementTree import fromstring

    from aiyo_au_nsw_cad_drawing.full79 import build_full79

    mix = (
        [[]]
        + [[["1BR", 55], ["2BR", 75]]] * 4
        + [[["2BR", 75], ["3BR", 95]]] * 4
        + [[["2BR", 75], ["2BR", 75]]]
    )
    levels = [
        {
            "id": "G" if not i else f"L{i}",
            "height_m": 3.15 if i else 2.8,
            "elevation_m": 2.8 + (i - 1) * 3.15 if i else 0,
            "rear_setback_m": 6,
            "dwellings": units,
        }
        for i, units in enumerate(mix)
    ]
    m = Stack(
        {
            "study_id": "APT_9S",
            "length_unit": "m",
            "revision": "R01",
            "site": {
                "area_m2": 655.9,
                "vertices": [[0, 0], [17.2, 0], [17.2, 38.148], [0, 38.148]],
            },
            "design": {
                "x": 3,
                "y": 5.43,
                "width": 11.2,
                "core": [1.68, 10.68, 7.84, 5.36],
                "levels": levels,
            },
        },
        {
            "street": "Union Road",
            "locality": "Penrith NSW 2750",
            "address": "64 Union Road",
            "lot": "Lot P DP 152527",
            "east": "60",
            "west": "66",
            "rear": "Vista Street",
            "historical": [],
            "preview_top": 32.15,
        },
    )
    pages = build_full79(m, "R05", {"slots": []}, tmp_path)
    ids = check_refs(pages)
    assert len(ids) == 79
    assert ids[0] == "A-000" and ids[-1] == "A-907"
    for page in pages:
        fromstring("".join(page.parts) + "</svg>")


def test_semantic_filenames():
    import re

    from aiyo_au_nsw_cad_drawing.register79 import SHEET_MANIFEST, sheet_slug
    from aiyo_au_nsw_cad_drawing.run import _study_prefix

    slugs = [sheet_slug(row[0]) for row in SHEET_MANIFEST]
    assert len(slugs) == 79
    assert len(set(slugs)) == 79
    assert all(re.fullmatch(r"[A-Za-z0-9_]+", s) and 1 <= len(s) <= 52 for s in slugs)
    assert _study_prefix({"address": "64 Union Road"}) == "64_Union_Rd_G9_Apartment"


def test_plugin_discovery_and_dev_cli(tmp_path):
    import ast
    from xml.etree.ElementTree import fromstring

    from aiyo_all_countries_shared.drawing import REGISTRY
    from aiyo_au_nsw_cad_drawing.cli_dev import preview_sheet, scaffold_sheet
    from aiyo_au_nsw_cad_drawing.register79 import SHEET_MANIFEST

    REGISTRY.discover("aiyo_au_nsw_cad_drawing.sheets")
    au_plugins = REGISTRY.list_plugins(jurisdiction="au-nsw")
    discovered_ids = {p.meta.sheet_id for p in au_plugins}
    assert len(discovered_ids) == 79
    assert discovered_ids == {row[0] for row in SHEET_MANIFEST}
    assert all(p.meta.title_en and p.meta.title_zh for p in au_plugins)

    for sid in ("A-040", "A-151", "A-301", "A-404"):
        svg_path, html_path = preview_sheet(sid, tmp_path / sid)
        assert svg_path.exists() and html_path.exists()
        fromstring(svg_path.read_text(encoding="utf-8"))
        assert "<svg" in html_path.read_text(encoding="utf-8")

    plugin_path = scaffold_sheet(
        "struct",
        "S-101",
        "Core Transfer Beam Plan",
        "核心筒轉移樑平面圖",
        50,
        tmp_path / "plugins",
    )
    assert plugin_path.exists()
    ast.parse(plugin_path.read_text(encoding="utf-8"))
    with pytest.raises(DrawingError):
        scaffold_sheet(
            "struct",
            "S-101",
            "Core Transfer Beam Plan",
            "核心筒轉移樑平面圖",
            50,
            tmp_path / "plugins",
        )


def test_case_agnostic_building_model(tmp_path):
    from xml.etree.ElementTree import fromstring

    from aiyo_au_nsw_cad_drawing.full79 import build_full79
    from aiyo_au_nsw_cad_drawing.model import BuildingModel

    levels = [
        {
            "id": "G" if not i else f"L{i}",
            "height_m": 3.5 if not i else 3.1,
            "elevation_m": 0.0 if not i else round(3.5 + (i - 1) * 3.1, 4),
            "rear_setback_m": 5.0,
            "dwellings": [] if not i else [["2BR", 78], ["2BR", 78]],
        }
        for i in range(6)
    ]
    model = BuildingModel(
        {
            "study_id": "GENERIC_G5",
            "length_unit": "m",
            "revision": "R01",
            "site": {
                "area_m2": 800.0,
                "vertices": [[0, 0], [20, 0], [20, 40], [0, 40]],
            },
            "design": {
                "x": 3.0,
                "y": 5.0,
                "width": 14.0,
                "core": [3.0, 10.0, 8.0, 6.0],
                "levels": levels,
            },
        },
        {
            "street": "Example Street",
            "locality": "Sydney NSW 2000",
            "address": "10 Example Street",
            "lot": "Lot 1 DP 999999",
            "east": "12",
            "west": "8",
            "rear": "Back Lane",
            "historical": [],
        },
    )
    assert model.frontage_m == 20.0
    assert model.unit_count == 10
    assert model.top == pytest.approx(19.0)
    pages = build_full79(model, "R01", {"slots": []}, tmp_path)
    assert len(check_refs(pages)) == 79
    for page in pages:
        fromstring("".join(page.parts) + "</svg>")

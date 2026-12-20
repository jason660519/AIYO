"""ADR-001 step 1: addresses, street names, lots and surveys live in the case, not in engine code."""

import re
from pathlib import Path

import pytest
from aiyo_all_countries_shared.drawing import REGISTRY
from aiyo_au_nsw_cad_drawing.case_text import NOT_RECORDED, fill_for, load_profile
from aiyo_au_nsw_cad_drawing.catalog import build_catalog_payload, render_sheet_svg
from aiyo_au_nsw_cad_drawing.full79 import PLUGIN_PACKAGE

ROOT = Path(__file__).resolve().parents[4]
CASE = re.compile(
    r"union[ _](road|rd)\b|\b6[046][ _]union|vista[ _]st|worth[ _]st|lord sheffield|westfield"
    r"|\b(DP ?152527|SP ?21164|DP ?880723)\b|POLE0\d|01_Block_94",
    re.IGNORECASE,
)
# A council name is legitimate in the council and state packs, never in the drawing engine.
COUNCIL = re.compile("penrith", re.IGNORECASE)
TEXT = {".py", ".json", ".toml", ".md", ".csv"}


def _hits(pattern, *globs):
    return [
        f"{path.relative_to(ROOT)}:{n}: {line.strip()[:100]}"
        for glob in globs
        for path in ROOT.glob(glob)
        if path.suffix in TEXT and "__pycache__" not in path.parts
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if pattern.search(line) or pattern.search(path.name)
    ]


def test_no_case_identifiers_in_engine_code():
    assert not _hits(CASE, "packages/*/src/**/*", "services/*/*/src/**/*")


def test_no_council_name_in_the_drawing_engine():
    assert not _hits(
        COUNCIL,
        "packages/All_Countries_Shared/src/aiyo_all_countries_shared/drawing/**/*",
        "services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/src/**/*",
    )


def test_another_site_never_shows_the_sample_site():
    REGISTRY.discover(PLUGIN_PACKAGE)
    for plugin in REGISTRY.list_plugins():
        svg, name = render_sheet_svg(plugin.meta.sheet_id, fixture_id="generic_g5")
        for pattern in (CASE, COUNCIL):
            assert not pattern.search(svg) and not pattern.search(name), plugin.meta.sheet_id


@pytest.mark.parametrize("fixture", ["sample_g9", "generic_g5"])
def test_every_token_is_filled(fixture):
    catalog = build_catalog_payload(fixture_id=fixture)
    assert "{" not in "".join(s["title_en"] + s["filename"] + "".join(s["regulations"]) for s in catalog["sheets"])
    for sheet in catalog["sheets"]:
        text = re.sub(r"<[^>]*>", "", render_sheet_svg(sheet["sheet_id"], fixture_id=fixture)[0])
        assert not re.search(r"[{}]", text), sheet["sheet_id"]


def test_missing_fact_is_stated_and_capitals_follow_the_token():
    profile = {"address": "12 Sample Road", "street": "Sample Road", "locality": "Suburb NSW 2000", "east": "10"}
    assert fill_for(profile, "{EAST_NO} {STREET_SHORT}, {site_no} {street_name}") == "10 SAMPLE RD, 12 Sample"
    assert fill_for(profile, "{fact_entry_decision}") == NOT_RECORDED
    assert fill_for(profile, "{unknown}") == "{unknown}"


def test_option_profile_overrides_the_site_context(tmp_path):
    (tmp_path / "02_Site_Intelligence").mkdir()
    (tmp_path / "02_Site_Intelligence/site_context.json").write_text('{"dcp": "Site DCP", "latitude": -33.0}')
    assert load_profile(tmp_path, {"dcp": "Option DCP"}) == {"dcp": "Option DCP", "latitude": -33.0}
    assert load_profile(tmp_path / "none", {"dcp": "X"}) == {"dcp": "X"}

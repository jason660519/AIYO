"""Full 79-sheet architectural drawing set builder (100% plugin-driven)."""

from __future__ import annotations

from pathlib import Path

from aiyo_all_countries_shared.drawing import REGISTRY, SheetContext

from .register79 import SHEET_INDEX, Sheet79

PLUGIN_PACKAGE = "aiyo_au_nsw_cad_drawing.sheets"


def build_full79(m, rev: str, ev: dict, facade_dir: Path | None) -> list[Sheet79]:
    """Build all 79 A1 sheets from auto-discovered one-sheet-per-file plugins."""
    m.validate_general()
    REGISTRY.discover(PLUGIN_PACKAGE)
    ctx = SheetContext(model=m, revision=rev, ev=ev, facade_dir=facade_dir)
    pages = [
        plugin.render(ctx)
        for plugin in REGISTRY.list_plugins(jurisdiction="au-nsw")
        if plugin.meta.sheet_id in SHEET_INDEX
    ]
    ids = [pg.view.sheet for pg in pages]
    if len(ids) != len(set(ids)):
        dupes = sorted({s for s in ids if ids.count(s) > 1})
        raise ValueError(f"Duplicate sheets generated: {dupes}")
    pages.sort(key=lambda pg: SHEET_INDEX[pg.view.sheet])
    if len(pages) != len(SHEET_INDEX):
        missing = sorted(set(SHEET_INDEX) - set(ids))
        raise ValueError(f"Expected {len(SHEET_INDEX)} sheets, got {len(pages)}; missing: {missing}")
    return pages

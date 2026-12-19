"""A-902: B1 Excavation Footprint (445.56 m²) & Shoring Plan (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_site_works
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-902",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='B1 Excavation Footprint (445.56 m²) & Shoring Plan',
    title_zh='B1 開挖範圍 (445.56 m²) 與連續壁支撐計畫',
    regulations=("Penrith DCP 2014", "AS 3500.3"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-902", ctx.revision, ctx.model.profile)
    draw_site_works(p, ctx.model, 'B1 EXCAVATION FOOTPRINT (445.56 m²), SECANT-PILE SHORING & CUT PLAN (1:200)', 'EXCAV', '15.80 × 28.20 m = 445.56 m² (+165.06 m² vs 9-bay 280.50 m²). 0.70 m East/West clearance requires secant-pile shoring & geotechnical monitoring.', alert=True)
    return p

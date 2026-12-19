"""A-724: 66 Union Road Separation & Visual Privacy Check (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_height_separation
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-724",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='66 Union Road Separation & Visual Privacy Check',
    title_zh='66 Union Road（西側）棟距與視線隱私檢討',
    regulations=("Penrith LEP 2010 Cl 4.3", "ADG 3F-1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-724", ctx.revision, ctx.model.profile)
    draw_height_separation(p, ctx.model, '66 UNION ROAD (WEST) SEPARATION (3.0 m SETBACK) & VISUAL PRIVACY CHECK', 'WEST', alert=False)
    return p

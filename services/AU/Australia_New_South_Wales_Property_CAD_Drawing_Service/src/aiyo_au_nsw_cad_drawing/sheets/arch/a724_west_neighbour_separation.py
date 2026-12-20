"""A-724: West neighbour Separation & Visual Privacy Check (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_height_separation
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-724",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='{west_no} {street} Separation & Visual Privacy Check',
    title_zh='{west_no} {street}（西側）棟距與視線隱私檢討',
    regulations=("{lep} Cl 4.3", "ADG 3F-1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-724", ctx.revision, ctx.model.profile)
    draw_height_separation(p, ctx.model, '{west_no} {STREET} (WEST) SEPARATION (3.0 m SETBACK) & VISUAL PRIVACY CHECK', 'WEST', alert=False)
    return p

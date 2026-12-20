"""A-723: East neighbour Separation & Visual Privacy Check (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_height_separation
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-723",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='{east_no} {street} Separation & Visual Privacy Check',
    title_zh='{east_no} {street}（東側）棟距與視線隱私檢討',
    regulations=("{lep} Cl 4.3", "ADG 3F-1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-723", ctx.revision, ctx.model.profile)
    draw_height_separation(p, ctx.model, '{east_no} {STREET} (EAST) SEPARATION (3.0 m SETBACK) & VISUAL PRIVACY CHECK', 'EAST', alert=False)
    return p

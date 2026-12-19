"""A-721: Existing Ground to Roof & Parapet Height Check (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_height_separation
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-721",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='Existing Ground to Roof & Parapet Height Check',
    title_zh='地面至屋頂女兒牆與突出物高度檢討',
    regulations=("Penrith LEP 2010 Cl 4.3", "ADG 3F-1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-721", ctx.revision, ctx.model.profile)
    draw_height_separation(p, ctx.model, 'EXISTING GROUND TO ROOF (31.15 m) & CORE OVERRUN (32.15 m) HEIGHT CHECK', 'HEIGHT', alert=False)
    return p

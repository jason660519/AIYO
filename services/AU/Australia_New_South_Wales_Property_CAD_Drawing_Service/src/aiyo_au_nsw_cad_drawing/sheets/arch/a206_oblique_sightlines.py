"""A-206: Oblique Street Sightlines & Stepped Roof Profile (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_streetscape_sheet
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-206",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='Oblique Street Sightlines & Stepped Roof Profile',
    title_zh='斜向街景視線與退縮屋頂輪廓',
    regulations=("ADG 3C-1", "Penrith DCP 2014"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-206", ctx.revision, ctx.model.profile)
    draw_streetscape_sheet(p, ctx.model, 'OBLIQUE STREET SIGHTLINES & STEPPED L8/L9 ROOF PROFILE (1:200)', oblique=True)
    return p

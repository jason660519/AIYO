"""A-725: Neighbour Existing Windows & Solar Impact Screening (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_height_separation
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-725",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='Neighbour Existing Windows & Solar Impact Screening',
    title_zh='鄰棟既有開窗與日照隱私影響篩檢',
    regulations=("Penrith LEP 2010 Cl 4.3", "ADG 3F-1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-725", ctx.revision, ctx.model.profile)
    draw_height_separation(p, ctx.model, 'NEIGHBOUR EXISTING WINDOWS & SOLAR / OVERLOOKING IMPACT SCREENING', 'WINDOWS', alert=False)
    return p

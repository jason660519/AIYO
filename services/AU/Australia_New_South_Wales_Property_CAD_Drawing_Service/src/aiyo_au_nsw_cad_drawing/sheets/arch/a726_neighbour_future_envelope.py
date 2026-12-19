"""A-726: Neighbour Future Redevelopment Scenario Envelope (1:500) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_height_separation
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-726",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=500,
    title_en='Neighbour Future Redevelopment Scenario Envelope',
    title_zh='鄰地未來重建情境包絡檢討',
    regulations=("Penrith LEP 2010 Cl 4.3", "ADG 3F-1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-726", ctx.revision, ctx.model.profile)
    draw_height_separation(p, ctx.model, 'NEIGHBOUR FUTURE REDEVELOPMENT SCENARIO ENVELOPE (1:500)', 'FUTURE', alert=False)
    return p

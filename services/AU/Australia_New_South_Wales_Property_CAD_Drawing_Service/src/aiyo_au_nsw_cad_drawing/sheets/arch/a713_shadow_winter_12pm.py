"""A-713: Winter Solstice Shadow Diagram — 12:00 PM (1:500) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_shadow_diagram
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-713",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=500,
    title_en='Winter Solstice Shadow Diagram — 12:00 PM',
    title_zh='冬至中午 12:00 陰影圖',
    regulations=("ADG 3B-2", "Penrith DCP 2014"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-713", ctx.revision, ctx.model.profile)
    draw_shadow_diagram(p, ctx.model, 'WINTER SOLSTICE SHADOW DIAGRAM — 21 JUNE 12:00 PM (1:500)', 12)
    return p

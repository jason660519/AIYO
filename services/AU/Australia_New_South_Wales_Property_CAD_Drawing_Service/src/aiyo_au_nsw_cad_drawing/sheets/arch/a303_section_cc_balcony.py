"""A-303: Section C-C — Street Balcony & Living Interface (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_section_standard
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-303",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Section C-C — Street Balcony & Living Interface',
    title_zh='剖面圖 C-C（臨街陽台、防窺百葉與客廳介面）',
    regulations=("ADG 3F-1", "Penrith DCP 2014"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-303", ctx.revision, ctx.model.profile)
    draw_section_standard(p, ctx.model, 'SECTION C-C — STREET BALCONY, BRONZE LOUVERS & L8/L9 TERRACE INTERFACE (1:100)', 'balcony')
    return p

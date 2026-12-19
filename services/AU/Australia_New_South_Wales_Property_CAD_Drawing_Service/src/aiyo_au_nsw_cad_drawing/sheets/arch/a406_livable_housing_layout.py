"""A-406: Livable Housing Layout & Wet-Area Turning Circles (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_unit_study
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-406",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en='Livable Housing Layout & Wet-Area Turning Circles',
    title_zh='通用宜居住宅與濕區迴轉圓檢討',
    regulations=("ADG 4D-1", "AS 4299"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-406", ctx.revision, ctx.model.profile)
    draw_unit_study(
        p, 'LIVABLE HOUSING LAYOUT (SILVER / GOLD) — WET-AREA TURNING CIRCLES & REINFORCED WALLS', '2BR', True, 0.0, False, [['Toilet Access', '1,200 × 900 mm clear in front', 'Ground/visitable WC circulation'], ['Hobless Shower', '1,160 × 1,100 mm recess', 'Reinforced grab-rail walls (1,100 N)'], ['Internal Doors', '820 mm min clear opening', 'Lever handles @ 900–1,100 mm AFFL'], ['Balcony Threshold', 'Flush / <= 5 mm transition', 'Integrated linear threshold drain']],
        alert=False, turning_circles=True, show_l9_front_mini=False,
    )
    return p

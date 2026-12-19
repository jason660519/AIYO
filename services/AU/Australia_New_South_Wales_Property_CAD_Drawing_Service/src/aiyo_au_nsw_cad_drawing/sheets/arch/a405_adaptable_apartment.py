"""A-405: Adaptable Apartment — Pre & Post Adaptation (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_unit_study
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-405",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en='Adaptable Apartment — Pre & Post Adaptation',
    title_zh='無障礙可改裝住宅戶型（AS 4299）',
    regulations=("ADG 4D-1", "AS 4299"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-405", ctx.revision, ctx.model.profile)
    draw_unit_study(
        p, 'ADAPTABLE APARTMENT (AS 4299 CLASS C) — PRE & POST ADAPTATION WITH 1,540 mm TURNING CIRCLES', '2BR', False, 0.0, False, [['Entry & Corridor', '1,000 mm clear door / 1,200 mm', 'Step-free threshold from lift lobby'], ['Bathroom Adaptation', '1,540 mm turning + hobless', 'Removable vanity & wall reinforcement'], ['Kitchen Adaptation', '1,550 mm clear floor space', 'Removable under-bench carcass zone'], ['Master Bedroom', '1,000 mm clear bed perimeter', '1,540 mm wheelchair turning circle']],
        alert=False, turning_circles=True, show_l9_front_mini=False,
    )
    return p

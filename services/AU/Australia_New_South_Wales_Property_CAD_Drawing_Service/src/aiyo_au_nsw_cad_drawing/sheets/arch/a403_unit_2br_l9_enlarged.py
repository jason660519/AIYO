"""A-403: Apartment Type 2BR Rear & L9 Revised Variations (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_unit_study
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-403",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en='Apartment Type 2BR Rear & L9 Revised Variations',
    title_zh='後向二房與頂層 L9 修正戶型 1:50',
    regulations=("ADG 4D-1", "AS 4299"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-403", ctx.revision, ctx.model.profile)
    draw_unit_study(
        p, 'R05 REVISED L9 PENTHOUSE VARIATIONS — FRONT DINING >= 1.35 m & REAR NEW 11.0 m² POS BALCONY', '2BR_L9', True, 0.0, True, [['L9 Rear POS (RESOLVED)', '5,000 × 2,200 mm = 11.0 m²', 'New recessed South balcony (was missing in R04)'], ['L9 Front Terrace', '11,200 × 2,600 mm = 29.1 m²', 'Stepped -2.60 m front setback (-28.08 m² GFA)'], ['L9 Front Dining Pass', '>= 1,350 mm clear', 'L-kitchen re-oriented to core wall (R04 pinch fixed)'], ['Bed 1 / Bed 2', '3.70×3.60 / 3.70×3.50 m', 'Full ADG room dimensions retained']],
        alert=True, turning_circles=False, show_l9_front_mini=True,
    )
    return p

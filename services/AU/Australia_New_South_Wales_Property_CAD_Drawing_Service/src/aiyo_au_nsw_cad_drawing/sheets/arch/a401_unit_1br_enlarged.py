"""A-401: Apartment Type 1BR — Enlarged Study (L1–L4) (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_unit_study
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-401",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en='Apartment Type 1BR — Enlarged Study (L1–L4)',
    title_zh='一房標準戶型 1:50 放大平面',
    regulations=("ADG 4D-1", "AS 4299"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-401", ctx.revision, ctx.model.profile)
    draw_unit_study(
        p, '1BR ENLARGED STUDY (L1–L4 REAR, 55 m²) — 1:50 (11.20 m = 224.0 mm ON A1 PAPER)', '1BR', True, 0.0, False, [['Internal GFA', '55.0 m²', 'ADG Min 50 m² — COMPLIES'], ['Living / Dining Width', '4,200 mm', 'ADG Min 3,600 mm — COMPLIES'], ['Master Bedroom', '3,650 × 3,500 mm', '12.8 m² (ADG >= 10 m²) — COMPLIES'], ['Private Open Space', '4,000 × 2,000 mm', '8.0 m² (ADG Min 8 m²) — COMPLIES']],
        alert=False, turning_circles=False, show_l9_front_mini=False,
    )
    return p

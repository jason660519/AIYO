"""A-402: Apartment Type 2BR Front — Enlarged Study (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_unit_study
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-402",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en='Apartment Type 2BR Front — Enlarged Study',
    title_zh='前向二房標準戶型 1:50 放大平面',
    regulations=("ADG 4D-1", "AS 4299"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-402", ctx.revision, ctx.model.profile)
    draw_unit_study(
        p, '2BR FRONT ENLARGED STUDY (L1–L8 FRONT, 75 m²) — L8 SETBACK -1.45 m SHOWN DASHED', '2BR', False, 1.45, False, [['Internal GFA', '75.0 m² (L8 -15.66 m²)', 'ADG Min 70 m² — COMPLIES (L1–L7)'], ['Living / Dining Width', '4,400 mm', 'ADG Min 4,000 mm — COMPLIES'], ['Bed 1 / Bed 2', '3.65×3.50 / 3.65×3.50 m', '12.8 m² / 12.8 m² — COMPLIES'], ['Front Balcony', '5,000 × 2,000 mm', '10.0 m² + EF-07 bronze privacy louvers']],
        alert=False, turning_circles=False, show_l9_front_mini=False,
    )
    return p

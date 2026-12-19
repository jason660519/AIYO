"""A-503: Upper-Level Setback Terrace & Parapet Coping Detail (1:10) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_balcony_or_parapet_detail
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-503",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=10,
    title_en="Upper-Level Setback Terrace & Parapet Coping Detail",
    title_zh="1:10 高層退縮露台防水與女兒牆壓頂詳圖",
    regulations=("AS 4654.2",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-503", ctx.revision, ctx.model.profile)
    draw_balcony_or_parapet_detail(
        p,
        "1:10 DETAIL — L8/L9 UPPER SETBACK TERRACE WATERPROOFING & PARAPET COPING",
        "SETBACK TERRACE UPSTAND, THERMAL INSULATION & PARAPET CAPPING",
        [
            ("PARAPET WALL (1,100 mm)", "200 mm masonry/RC upstand with 15° inward-sloping EF-06 metal coping"),
            ("TAPERED ROOF INSULATION", "R3.2 PIR board + torch-on double-layer bituminous membrane"),
            ("UPSTAND FLASHING", "Min 150 mm waterproof upstand + stainless over-flashing under sill"),
            ("OVERFLOW SCUPPER", "100 × 200 mm secondary overflow chute through parapet wall"),
        ],
        is_parapet=True,
    )
    return p

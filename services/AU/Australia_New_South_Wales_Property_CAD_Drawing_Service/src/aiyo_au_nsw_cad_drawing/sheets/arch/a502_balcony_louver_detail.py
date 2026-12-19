"""A-502: Balcony Edge, Balustrade & Bronze Louver Detail (1:10) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_balcony_or_parapet_detail
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-502",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=10,
    title_en="Balcony Edge, Balustrade & Bronze Louver Detail",
    title_zh="1:10 陽台邊緣、欄杆與古銅百葉詳圖",
    regulations=("AS 4654.2", "NCC 2022 Part D"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-502", ctx.revision, ctx.model.profile)
    draw_balcony_or_parapet_detail(
        p,
        "1:10 DETAIL — BALCONY EDGE, 1,000 mm BALUSTRADE & BRONZE LOUVER SCREEN (EF-07)",
        "BALCONY SLAB EDGE, WATERPROOFING HOB & BRONZE PRIVACY LOUVERS",
        [
            ("250 mm CANTILEVER SLAB", "Thermal break Schock Isokorb / acoustic joint at facade line"),
            ("1:80 FALL & WATERPROOFING", "Liquid membrane + screed + tile bed + drip groove underside"),
            ("1,000 mm BALUSTRADE", "EF-08 black powdercoat aluminium vertical pickets (max 100 mm gap)"),
            ("BRONZE LOUVERS (EF-07)", "50 × 100 mm extruded aluminium bronze privacy fins @ 150 mm cts"),
        ],
        is_parapet=False,
    )
    return p

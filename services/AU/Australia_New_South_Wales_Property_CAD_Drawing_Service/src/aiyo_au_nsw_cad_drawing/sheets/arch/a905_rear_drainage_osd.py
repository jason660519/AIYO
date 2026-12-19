"""A-905: Rear Yard Drainage, OSD Concept & Boundary Levels (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_site_works
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-905",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Rear Yard Drainage, OSD Concept & Boundary Levels',
    title_zh='後院排水、滯洪池 (OSD) 概念與地界高程',
    regulations=("Penrith DCP 2014", "AS 3500.3"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-905", ctx.revision, ctx.model.profile)
    draw_site_works(p, ctx.model, 'REAR YARD DRAINAGE, ON-SITE DETENTION (OSD) CONCEPT & BOUNDARY LEVELS (1:100)', 'OSD', 'Underground OSD tank (~18 m³ concept) located in rear/front deep soil margin discharging via gravity/pump to Union Rd kerb.', alert=False)
    return p

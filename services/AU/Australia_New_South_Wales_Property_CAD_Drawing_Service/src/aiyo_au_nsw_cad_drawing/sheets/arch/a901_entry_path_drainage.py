"""A-901: Entry Path Structure, Grades & Surface Drainage (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_site_works
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-901",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Entry Path Structure, Grades & Surface Drainage',
    title_zh='入口道路結構、坡度與表面排水',
    regulations=("Penrith DCP 2014", "AS 3500.3"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-901", ctx.revision, ctx.model.profile)
    draw_site_works(p, ctx.model, 'ENTRY PATH STRUCTURE, GRADES (1:20) & SURFACE DRAINAGE (1:100)', 'ENTRY', 'Continuous 1:20 accessible entry ramp + 2% cross-fall to grated strip drain protecting lobby & car lift portal.', alert=False)
    return p

"""A-906: Boundary Retaining Walls, Fencing & Privacy Screens (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_site_works
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-906",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Boundary Retaining Walls, Fencing & Privacy Screens',
    title_zh='地界擋土牆、隔音圍籬與隱私屏風',
    regulations=("{dcp}", "AS 3500.3"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-906", ctx.revision, ctx.model.profile)
    draw_site_works(p, ctx.model, 'BOUNDARY RETAINING WALLS, ACOUSTIC FENCING & PRIVACY SCREENS (1:100)', 'FENCE', '1,800 mm lapped-and-capped acoustic boundary fencing + reinforced concrete retaining walls along {east_no} & {west_no} {street_short} interfaces.', alert=False)
    return p

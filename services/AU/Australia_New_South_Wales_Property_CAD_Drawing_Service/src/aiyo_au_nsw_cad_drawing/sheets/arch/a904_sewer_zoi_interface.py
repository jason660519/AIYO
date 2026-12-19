"""A-904: Sewer, Footing & Zone-of-Influence Interface (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_site_works
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-904",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Sewer, Footing & Zone-of-Influence Interface',
    title_zh='污水管、基礎與 45° 影響區 (ZOI) 介面',
    regulations=("Penrith DCP 2014", "AS 3500.3"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-904", ctx.revision, ctx.model.profile)
    draw_site_works(p, ctx.model, 'SEWER MAIN, FOOTING & 45° ZONE-OF-INFLUENCE (SYDNEY WATER) INTERFACE (1:100)', 'SEWER', 'Pier-and-beam / secant-pile footings founded below 45° Zone of Influence of existing Sydney Water sewer main (confirm DBYD & survey).', alert=True)
    return p

"""A-903: Street Interface, Kerb & Service Crossover Section (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_site_works
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-903",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Street Interface, Kerb & Service Crossover Section',
    title_zh='街道介面、路緣與車道穿越剖面',
    regulations=("Penrith DCP 2014", "AS 3500.3"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-903", ctx.revision, ctx.model.profile)
    draw_site_works(p, ctx.model, 'STREET INTERFACE, KERB LAYBACK & SERVICE CROSSOVER SECTION (1:100)', 'KERB', 'West side crossover to vertical car lift. Survey, council crossover and stormwater crest design pending.', alert=False)
    return p

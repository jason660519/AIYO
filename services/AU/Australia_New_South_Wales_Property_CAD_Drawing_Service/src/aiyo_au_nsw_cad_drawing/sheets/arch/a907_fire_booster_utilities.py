"""A-907: Fire Booster, Electrical Substation & Utility Tie-Ins (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_site_works
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-907",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Fire Booster, Electrical Substation & Utility Tie-Ins',
    title_zh='消防加壓設備、電力變電與管線銜接',
    regulations=("Penrith DCP 2014", "AS 3500.3"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-907", ctx.revision, ctx.model.profile)
    draw_site_works(p, ctx.model, 'FIRE BOOSTER CABINET, ELECTRICAL SUBSTATION & UTILITY TIE-INS (1:100)', 'UTIL', 'Street-frontage Fire Hydrant Booster (AS 2419.1) + Endeavour Energy padmount/chamber coordination + NBN & potable water main tie-ins.', alert=False)
    return p

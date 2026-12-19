"""A-154: Waste Storage & Collection Route (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.floorplan import draw_operational_plan
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-154",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Waste Storage & Collection Route',
    title_zh='垃圾儲存間與清運路線圖',
    regulations=("AS 1428.1", "Penrith DCP 2014"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-154", ctx.revision, ctx.model.profile)
    draw_operational_plan(p, ctx.model, 'WASTE STORAGE & COLLECTION ROUTE (PENRITH DCP WASTE MANAGEMENT)', 'BIN ROOM: 6 × 660L MGBs (15.0 m²)', 'BIN TUG PATH (1,800 mm CLEAR, MAX 1:14)', 'KERBSIDE COLLECTION HOLDING PAD', '18 units require 3×660L general + 3×660L recycling MGBs, wash-down tap with floor waste to sewer, bulky waste bay (4 m²) & caretaker transfer route to Union Rd kerb.', 'waste')
    return p

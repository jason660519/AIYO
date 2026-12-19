"""A-153: Street-to-Lobby Accessible Path of Travel (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.floorplan import draw_operational_plan
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-153",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Street-to-Lobby Accessible Path of Travel',
    title_zh='街道至大廳無障礙動線圖',
    regulations=("AS 1428.1", "Penrith DCP 2014"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-153", ctx.revision, ctx.model.profile)
    draw_operational_plan(p, ctx.model, 'STREET-TO-LOBBY ACCESSIBLE PATH OF TRAVEL (AS 1428.1 / NCC PART D4)', '1:20 ACCESSIBLE WALKWAY (1,500 mm CLEAR)', '1,540 × 2,070 mm TURNING SPACE', 'STRETCHER LIFT ENTRY (1,100 mm DOOR)', 'Continuous step-free path from Union Rd footpath via 1:20 gradient walkway, 1,000 mm clear auto-entry door, TGSI hazard indicators & 1,540×2,070 mm lobby circulation.', 'access')
    return p

"""A-156: Roof Plant Screen, Solar PV & Maintenance Access (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.floorplan import draw_operational_plan
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-156",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Roof Plant Screen, Solar PV & Maintenance Access',
    title_zh='屋頂設備隔音百葉、太陽能 PV 與維修動線',
    regulations=("AS 1428.1", "Penrith DCP 2014"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-156", ctx.revision, ctx.model.profile)
    draw_operational_plan(p, ctx.model, 'ROOF PLANT SCREEN, 18 kW SOLAR PV ARRAY & SAFE MAINTENANCE ACCESS', 'ACOUSTIC PLANT SCREEN', '18 kW SOLAR PV ARRAY (36 × 500 W)', 'FALL-ARREST STATIC LINE & WALKWAY', 'Centralised heat-pump / HVAC condensers enclosed within acoustic louvre screen beside lift overrun. 36-panel PV array tilted 10° North for common-area BASIX offset.', 'solar')
    return p

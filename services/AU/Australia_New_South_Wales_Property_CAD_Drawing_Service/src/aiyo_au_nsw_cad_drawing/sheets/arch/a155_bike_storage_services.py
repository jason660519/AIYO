"""A-155: Bicycle Parking, Resident Storage & Services (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.floorplan import draw_operational_plan
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-155",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Bicycle Parking, Resident Storage & Services',
    title_zh='自行車停車、住戶儲藏室與機電服務空間',
    regulations=("AS 1428.1", "Penrith DCP 2014"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-155", ctx.revision, ctx.model.profile)
    draw_operational_plan(p, ctx.model, 'BICYCLE PARKING (22 RESIDENT + 4 VISITOR), STORAGE CAGES & SERVICES', '22 RESIDENT + 4 VISITOR BIKE RAILS', '18 RESIDENT STORAGE CAGES (6–10 m³)', 'MSB / NBN / HYDRANT BOOSTER ZONE', 'Class 2 bicycle storage per AS 2890.3 at Ground & B1 perimeter zones. Dedicated residential storage cages (6 m³ 1BR, 8 m³ 2BR, 10 m³ 3BR) coordinated with B1 transfer clearances.', 'bike')
    return p

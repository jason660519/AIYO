"""A-310: B1 Parking Clear Height, Transfer Beam & Services Zone (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_enlarged_section
from ...register79 import B, K, M, P, R, S, SLAB, T, W, Sheet79


@register_sheet(
    sheet_id="A-310",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en='B1 Parking Clear Height, Transfer Beam & Services Zone',
    title_zh='B1 停車淨高、核心筒轉移樑與管線空間',
    regulations=("NCC 2022 Class 2", "AS 2890.1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-310", ctx.revision, ctx.model.profile)
    draw_enlarged_section(
        p,
        'B1 PARKING CLEAR HEIGHT, 1,200 mm TRANSFER BEAM & SERVICES ZONE (1:50)',
        'B1 RL -3.200 m -> 2,300 mm CLEAR -> TRANSFER BEAM / SERVICES',
        [('GROUND SLAB & TRANSFER', '250 mm G slab + 1,200 mm deep RC core transfer beam', SLAB, R), ('SERVICES / SPRINKLER ZONE', '350 mm allowance for sprinklers, vents & cable trays', B, M), ('EV CLEAR HEADROOM', '2,300 mm min clear height (2,200 mm AS 2890.1 + AGV)', P, T), ('B1 BASE SLAB & RAIL', '300 mm RC raft + 150 mm flush AGV guide recess', S, K)],
        'CRITICAL STRUCTURAL NOTE: If 1,200 mm core transfer beam drops below Ground slab, B1 FFL must drop from -3.200 m to -3.850 m to retain 2,300 mm clear headroom!',
        alert=True,
        key_plan_mode='b1',
    )
    return p

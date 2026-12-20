"""A-307: Footpath-to-Lobby Threshold & Level Transition (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_enlarged_section
from ...register79 import B, K, M, P, R, S, SLAB, T, W, Sheet79


@register_sheet(
    sheet_id="A-307",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en='Footpath-to-Lobby Threshold & Level Transition',
    title_zh='人行道至大廳無障礙門檻高差剖面',
    regulations=("NCC 2022 Class 2", "AS 2890.1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-307", ctx.revision, ctx.model.profile)
    draw_enlarged_section(
        p,
        'FOOTPATH-TO-LOBBY ACCESSIBLE THRESHOLD & LEVEL TRANSITION (1:50)',
        '{STREET_SHORT} FOOTPATH -> 1:20 WALKWAY -> LOBBY FFL +0.000',
        [('COUNCIL FOOTPATH', 'Provisional RL -0.150 m (verify survey)', S, M), ('1:20 ACCESSIBLE RAMP', '3,000 mm length, 1:20 max grade', P, T), ('WEATHER THRESHOLD', 'Flush heel-safe drainage grate + 1,000 mm auto door', W, K), ('LOBBY FFL +0.000', 'Slip-resistant P4 tiles + TGSI warning strip', B, K)],
        'AS 1428.1 compliant continuous accessible path from {street_short} boundary to residential lobby and passenger lift.',
        alert=False,
        key_plan_mode='core',
    )
    return p

"""A-102: Typical Floor Plan L5–L8 — 2BR + 3BR Revised (L8 -1.45 m) (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.floorplan import draw_typical_floor
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-102",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Typical Floor Plan L5–L8 — 2BR + 3BR Revised (L8 -1.45 m)',
    title_zh='標準層平面圖 L5–L8（三房修正 + L8 退 1.45 m）',
    regulations=("ADG 4D-1", "NCC 2022 Class 2"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-102", ctx.revision, ctx.model.profile)
    draw_typical_floor(
        p, ctx.model,
        'R05 REVISED L5–L8 (FFL +15.400 TO +24.850 m): 3BR BED 3 RESOLVED >= 3.05 m • L8 FRONT SETBACK -1.45 m (-15.66 m²)',
        '3BR_R05', '2BR', 1.45, False,
        [['Rear Unit (North)', '3BR Revised', '95 m² int / 9.6 m² bal', 'RESOLVED: Bed 3 = 3.05 × 3.30 m (was 2.30 m)'], ['Front Unit (South)', '2BR', '75 m² int (L8 -15.66 m²)', 'L8 steps back 1.45 m from street line'], ['Central Core', '42.02 m²', '7.84 × 5.36 m', 'Dual fire stairs ST-1/ST-2 + Lift'], ['L5–L7 / L8 GFA', '242.21 / 226.55 m²', '-15.66 m² on L8', 'See A-404 for 1:50 enlarged 3BR']],
        'U3', 'A-404', alert=True,
    )
    return p

"""A-101: Typical Floor Plan L1–L4 — 1BR + 2BR (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.floorplan import draw_typical_floor
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-101",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Typical Floor Plan L1–L4 — 1BR + 2BR',
    title_zh='標準層平面圖 L1–L4（1BR + 2BR）',
    regulations=("ADG 4D-1", "NCC 2022 Class 2"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-101", ctx.revision, ctx.model.profile)
    draw_typical_floor(
        p, ctx.model,
        'TYPICAL FLOOR L1–L4 (FFL +2.800 TO +12.250 m): REAR 1BR (55 m²) + FRONT 2BR (75 m²) + DUAL-STAIR CORE',
        '1BR', '2BR', 0.0, False,
        [['Rear Unit (South)', '1BR', '55 m² int / 8 m² bal', 'No direct winter sun at rear glazing'], ['Front Unit (North)', '2BR', '75 m² int / 10 m² bal', 'North sun, {street_short} outlook + louvers'], ['Central Core', '42.02 m²', '7.84 × 5.36 m', 'Dual fire stairs ST-1/ST-2 + Lift'], ['Gross Plate', '299.24 m²', '11.20 × 26.718 m', 'Screen GFA = 242.21 m² / floor']],
        'U1', 'A-401', alert=False,
    )
    return p

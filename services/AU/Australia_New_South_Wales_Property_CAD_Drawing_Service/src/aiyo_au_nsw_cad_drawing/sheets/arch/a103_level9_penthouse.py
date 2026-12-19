"""A-103: Level 9 Penthouse Plate — 2BR + 2BR Revised (-2.60 m) (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.floorplan import draw_typical_floor
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-103",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Level 9 Penthouse Plate — 2BR + 2BR Revised (-2.60 m)',
    title_zh='頂層 L9 平面圖（前退 2.60 m + 後戶 11 m² 陽台）',
    regulations=("ADG 4D-1", "NCC 2022 Class 2"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-103", ctx.revision, ctx.model.profile)
    draw_typical_floor(
        p, ctx.model,
        'R05 REVISED L9 PENTHOUSE (FFL +28.000 m): FRONT SETBACK -2.60 m (-28.08 m²) • DINING >= 1.35 m • REAR NEW 11.0 m² POS',
        '2BR_L9', '2BR_L9', 2.6, True,
        [['Rear Unit (North)', '2BR Penthouse', '75 m² + 11.0 m² POS', 'RESOLVED: New recessed 2.20×5.00 m balcony'], ['Front Unit (South)', '2BR Penthouse', '2.60 m terrace (-28.08 m²)', 'RESOLVED: L-kitchen gives >=1.35 m dining pass'], ['Central Core', '42.02 m²', '7.84 × 5.36 m', 'Lift overrun above to RL +32.150 m'], ['L9 Screen GFA', '214.13 m²', '-28.08 m² deduction', 'See A-403 for 1:50 L9 enlarged study']],
        'L9', 'A-403', alert=True,
    )
    return p

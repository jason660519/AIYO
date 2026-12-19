"""A-309: Entry Cross-Fall, Strip Drain & Stormwater Capture (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_enlarged_section
from ...register79 import B, K, M, P, R, S, SLAB, T, W, Sheet79


@register_sheet(
    sheet_id="A-309",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en='Entry Cross-Fall, Strip Drain & Stormwater Capture',
    title_zh='入口橫向洩水坡度、截水溝與雨水截留',
    regulations=("NCC 2022 Class 2", "AS 2890.1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-309", ctx.revision, ctx.model.profile)
    draw_enlarged_section(
        p,
        'ENTRY CROSS-FALL, STRIP DRAIN & STORMWATER CAPTURE (1:50)',
        '2% CROSS-FALL -> 200 mm GRATED STRIP DRAIN -> OSD SUMP',
        [('PAVEMENT CROSS-FALL', '2.0% fall away from building facade', S, K), ('STRIP DRAIN', 'Class D 200 mm heel-safe galvanised trench grate', P, T), ('SILT ARRESTOR PIT', '600 × 600 mm removable basket prior to pump/OSD', W, K), ('B1 WATERPROOFING', 'Crystalline admixture + external sheet membrane', B, R)],
        'Captures driveway runoff before car lift threshold to protect B1 basement from stormwater ingress.',
        alert=False,
        key_plan_mode='b1',
    )
    return p

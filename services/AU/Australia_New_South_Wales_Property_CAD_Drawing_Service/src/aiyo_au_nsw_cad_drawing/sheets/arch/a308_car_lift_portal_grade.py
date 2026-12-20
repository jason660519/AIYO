"""A-308: Car Lift Portal Longitudinal Grade & Kerb Interface (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_enlarged_section
from ...parking import transfer_deck
from ...register79 import B, K, M, P, R, S, Sheet79, T, W


@register_sheet(
    sheet_id="A-308",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en='Car Lift Portal Longitudinal Grade & Kerb Interface',
    title_zh='汽車升降機出入口縱向坡度與路緣介面',
    regulations=("NCC 2022 Class 2", "AS 2890.1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-308", ctx.revision, ctx.model.profile)
    # The handover side follows the driveway; never hard-code it (pitfall P24).
    side = transfer_deck(ctx.model)["ground_driveway"]["side"]
    draw_enlarged_section(
        p,
        'CAR LIFT PORTAL LONGITUDINAL GRADE & KERB INTERFACE (1:50)',
        f'{{STREET_SHORT}} KERB -> {side} HANDOVER -> VERTICAL LIFT ONLY',
        [('KERB LAYBACK', 'Council standard heavy-duty vehicular crossing', S, M), ('TRANSITION APRON', 'Level EV transfer zone. Kerb and flood crest subject to review', P, T), ('PORTAL HEADROOM', '2,400 mm min clear height, 250 mm RC door jambs', B, R), ('CAR LIFT PLATFORM', '3,450 × 6,260 mm hydraulic/traction platform to B1', W, K)],
        'No ramp to B1. Verify crossover grade, drainage, flood protection and lift equipment.',
        alert=True,
        key_plan_mode='b1',
    )
    return p

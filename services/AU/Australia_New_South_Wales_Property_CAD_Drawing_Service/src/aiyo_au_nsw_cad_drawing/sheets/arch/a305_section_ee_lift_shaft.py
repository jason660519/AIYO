"""A-305: Section E-E — Lift Shaft, Machine Space & Overrun (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_enlarged_section
from ...register79 import B, K, M, P, R, S, SLAB, T, W, Sheet79


@register_sheet(
    sheet_id="A-305",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en='Section E-E — Lift Shaft, Machine Space & Overrun',
    title_zh='剖面圖 E-E（電梯井道、機坑與頂部突出空間）',
    regulations=("NCC 2022 Class 2", "AS 2890.1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-305", ctx.revision, ctx.model.profile)
    draw_enlarged_section(
        p,
        'SECTION E-E — PASSENGER / STRETCHER LIFT SHAFT, PIT & OVERRUN (1:50)',
        'STRETCHER LIFT SHAFT (2,200 × 2,300 mm)',
        [('OVER-RUN ZONE', '4,150 mm above top FFL', P, T), ('LIFT CAR (13P STRETCHER)', '1,400 × 2,000 mm internal car', W, K), ('FIRE-ISOLATED SHAFT', '200 mm RC / masonry FRL 120/120/120', SLAB, K), ('B1 LIFT PIT', '1,500 mm pit depth below RL -3.200 m', B, R)],
        'MRL traction stretcher lift serving B1 to top residential floor. Confirm pit waterproofing & sump pump below RL -4.700 m.',
        alert=False,
        key_plan_mode='core',
    )
    return p

"""A-306: Section F-F — Dual Fire Stairs & Egress Path Study (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_enlarged_section
from ...register79 import B, K, M, P, R, S, SLAB, T, W, Sheet79


@register_sheet(
    sheet_id="A-306",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en='Section F-F — Dual Fire Stairs & Egress Path Study',
    title_zh='剖面圖 F-F（雙安全逃生梯與避難動線檢討）',
    regulations=("NCC 2022 Class 2", "AS 2890.1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-306", ctx.revision, ctx.model.profile)
    draw_enlarged_section(
        p,
        'SECTION F-F — DUAL FIRE-ISOLATED STAIRS & EGRESS PATH (NCC >25 m, 1:50)',
        'FIRE STAIRS ST-1 & ST-2 (2 × 2,500 × 5,360 mm)',
        [('STAIR FLIGHT GEOMETRY', '18 risers @ 175 mm / going 280 mm', W, K), ('CLEAR WIDTH & HEADROOM', '1,000 mm min clear / 2,000 mm headroom', P, T), ('PRESSURISATION & FRL', 'NCC >25 m effective height — stair pressurisation', B, R), ('GROUND DISCHARGE', 'Direct fire-isolated exit to {street_short} open space', S, K)],
        'Dual fire-isolated stairs inside 42.02 m² central core address NCC Vol 1 D2D3 (>25 m effective height). Fire engineering confirmation required.',
        alert=True,
        key_plan_mode='core',
    )
    return p

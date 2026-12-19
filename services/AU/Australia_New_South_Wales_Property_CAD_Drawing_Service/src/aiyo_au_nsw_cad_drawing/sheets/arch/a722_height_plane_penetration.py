"""A-722: Height Plane Penetration — Roof +2.55 m / Core +3.55 m (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_height_separation
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-722",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='Height Plane Penetration — Roof +2.55 m / Core +3.55 m',
    title_zh='高度控制面突破量檢討（屋面 +2.55m / 核心筒 +3.55m）',
    regulations=("Penrith LEP 2010 Cl 4.3", "ADG 3F-1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-722", ctx.revision, ctx.model.profile)
    draw_height_separation(p, ctx.model, 'HEIGHT PLANE PENETRATION — ROOF +2.55 m / CORE +3.55 m vs 28.60 m CONTROL', 'PENETRATION', alert=True)
    return p

"""A-201: North Elevation — Union Road Street Frontage (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_level_datums, draw_short_elevation
from ...register79 import R, Sheet79


@register_sheet(
    sheet_id="A-201",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='North Elevation — Union Road Street Frontage',
    title_zh='北立面圖（Union Road 臨街正面）',
    regulations=("ADG 3C-1", "Penrith DCP 2014"),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-201", ctx.revision, m.profile)
    p.banner('NORTH ELEVATION — UNION ROAD STREET FRONTAGE (1:100)')
    base_y, k, ox = 455.0, 10.0, 220.0
    span = m.w * k
    draw_short_elevation(p, m, ox, base_y, k, front=True)
    draw_level_datums(p, m, ox, ox + span, base_y, k)
    p.dim(ox, base_y + 42, ox + span, base_y + 42, f"{round(m.w * 1000):,} mm ({span:.1f} mm @ 1:100)")
    p.dim(ox - 28, base_y, ox - 28, base_y - m.top * k, f"{round(m.top * 1000):,} mm (ROOF PARAPET)")
    p.note("MATERIAL PALETTE", "EF-01 Reclaimed Warm Brick, EF-02 Dark Plinth Brick, EF-03 Warm White Balcony Frame, EF-07 Bronze Privacy Louvers, EF-08 Black Powdercoat, EF-09 Double Glazing.")
    p.note("HEIGHT & STEPPING", f"Upper levels step back from frontage. Roof parapet RL +{m.top:.3f} m; confirm LEP bonus height pathway.", R)
    p.key_plan('front')
    return p

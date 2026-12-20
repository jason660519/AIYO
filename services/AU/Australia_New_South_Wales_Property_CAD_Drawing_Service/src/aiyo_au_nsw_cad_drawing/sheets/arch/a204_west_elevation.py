"""A-204: West Elevation — Facing West neighbour (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_level_datums, draw_long_elevation
from ...register79 import R, Sheet79


@register_sheet(
    sheet_id="A-204",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='West Elevation — Facing {west_no} {street}',
    title_zh='西側面圖（面向 {west_no} {street}）',
    regulations=("ADG 3C-1", "{dcp}"),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-204", ctx.revision, m.profile)
    p.banner('WEST ELEVATION — FACING {west_no} {STREET} (1:100)')
    base_y, k, ox = 455.0, 10.0, 120.0
    span = m.depth * k
    draw_long_elevation(p, m, ox, base_y, k, east=False)
    draw_level_datums(p, m, ox, ox + span, base_y, k)
    p.dim(ox, base_y + 42, ox + span, base_y + 42, f"{round(m.depth * 1000):,} mm ({span:.1f} mm @ 1:100)")
    p.dim(ox - 28, base_y, ox - 28, base_y - m.top * k, f"{round(m.top * 1000):,} mm (ROOF PARAPET)")
    p.note("MATERIAL PALETTE", "EF-01 Reclaimed Warm Brick, EF-02 Dark Plinth Brick, EF-03 Warm White Balcony Frame, EF-07 Bronze Privacy Louvers, EF-08 Black Powdercoat, EF-09 Double Glazing.")
    p.note("HEIGHT & STEPPING", f"Upper levels step back from frontage. Roof parapet RL +{m.top:.3f} m; confirm LEP bonus height pathway.", R)
    p.key_plan('west')
    return p

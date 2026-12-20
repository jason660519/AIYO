"""A-803: Pedestrian View — From West neighbour (West) (NTS) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_render_sheet
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-803",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=None,
    title_en='Pedestrian View — From {west_no} {street} (West)',
    title_zh='人行視角（自西側 {west_no} {street} 望向本案）',
    regulations=("ADG 3C-1",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-803", ctx.revision, ctx.model.profile)
    draw_render_sheet(p, ctx.facade_dir, p.render_file("from_west"), 'Blender 3D Streetscape Model R02 — Pedestrian View From {west_no} {street} (West)', 'front')
    return p

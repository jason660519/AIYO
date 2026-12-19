"""A-802: Pedestrian View — From 60 Union Road (East) (NTS) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_render_sheet
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-802",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=None,
    title_en='Pedestrian View — From 60 Union Road (East)',
    title_zh='人行視角（自東側 60 Union Road 望向本案）',
    regulations=("ADG 3C-1",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-802", ctx.revision, ctx.model.profile)
    draw_render_sheet(p, ctx.facade_dir, 'APT_G9_02_From60_R02.png', 'Blender 3D Streetscape Model R02 — Pedestrian View From 60 Union Road (East)', 'front')
    return p

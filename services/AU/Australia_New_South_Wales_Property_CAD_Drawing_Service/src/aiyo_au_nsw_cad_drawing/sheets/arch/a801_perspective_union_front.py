"""A-801: Street-Level Perspective — Union Road Front (NTS) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_render_sheet
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-801",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=None,
    title_en='Street-Level Perspective — Union Road Front',
    title_zh='街景透視圖（Union Road 正面）',
    regulations=("ADG 3C-1",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-801", ctx.revision, ctx.model.profile)
    draw_render_sheet(p, ctx.facade_dir, 'APT_G9_01_Union_R02.png', 'Blender 3D Streetscape Model R02 — Street-Level Perspective (Union Road Front)', 'front')
    return p

"""A-804: Axonometric Massing — Street & East Context (NTS) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_render_sheet
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-804",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=None,
    title_en='Axonometric Massing — Street & East Context',
    title_zh='等角量體渲染圖（街道與東側鄰棟）',
    regulations=("ADG 3C-1",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-804", ctx.revision, ctx.model.profile)
    draw_render_sheet(p, ctx.facade_dir, 'APT_G9_05_Axo_R02.png', 'Blender 3D Streetscape Model R02 — Axonometric Massing (Street & East Context)', 'front')
    return p

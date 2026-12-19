"""A-805: Rear Yard Perspective & Overshadowing Context (NTS) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_render_sheet
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-805",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=None,
    title_en='Rear Yard Perspective & Overshadowing Context',
    title_zh='後院透視圖與遮蔭環境',
    regulations=("ADG 3C-1",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-805", ctx.revision, ctx.model.profile)
    draw_render_sheet(p, ctx.facade_dir, 'APT_G9_06_Rear_R02.png', 'Blender 3D Streetscape Model R02 — Rear Yard Perspective & Overshadowing Context', 'rear')
    return p

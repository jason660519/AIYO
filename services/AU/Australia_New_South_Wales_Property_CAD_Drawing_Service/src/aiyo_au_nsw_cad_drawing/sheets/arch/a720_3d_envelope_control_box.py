"""A-720: 3D Building Envelope vs Provisional Control Box (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_height_separation
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-720",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='3D Building Envelope vs Provisional Control Box',
    title_zh='3D 建築量體包絡與暫用高度控制盒檢討',
    regulations=("Penrith LEP 2010 Cl 4.3", "ADG 3F-1"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-720", ctx.revision, ctx.model.profile)
    draw_height_separation(p, ctx.model, '3D BUILDING ENVELOPE vs PROVISIONAL CONTROL BOX (28.60 m / FSR 2.860)', 'ENVELOPE', alert=True)
    return p

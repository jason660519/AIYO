"""A-304: Section D-D — Rear Yard & Neighbour Sightline (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_section_standard
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-304",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Section D-D — Rear Yard & Neighbour Sightline',
    title_zh='剖面圖 D-D（後院、深層土壤與北向視線）',
    regulations=("ADG 3F-1", "Penrith DCP 2014"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-304", ctx.revision, ctx.model.profile)
    draw_section_standard(p, ctx.model, 'SECTION D-D — REAR YARD, DEEP SOIL & NORTH NEIGHBOUR SIGHTLINE (1:100)', 'rear')
    return p

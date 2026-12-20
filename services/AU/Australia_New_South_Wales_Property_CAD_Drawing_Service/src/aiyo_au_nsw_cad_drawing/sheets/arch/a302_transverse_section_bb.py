"""A-302: Transverse Section B-B — Side Boundaries 60 to 66 (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_section_standard
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-302",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en='Transverse Section B-B — Side Boundaries 60 to 66',
    title_zh='橫剖面圖 B-B（東西地界、3m 退縮與鄰居棟距）',
    regulations=("ADG 3F-1", "{dcp}"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-302", ctx.revision, ctx.model.profile)
    draw_section_standard(p, ctx.model, 'TRANSVERSE SECTION B-B — SIDE BOUNDARIES {east_no} TO {west_no} {STREET_SHORT} & B1 SHORING (1:100)', 'transverse')
    return p

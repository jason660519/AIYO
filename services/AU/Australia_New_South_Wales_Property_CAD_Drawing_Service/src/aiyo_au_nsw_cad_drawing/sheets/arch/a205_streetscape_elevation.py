"""A-205: Continuous Streetscape — 60 / 64 / 66 Union Road (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_streetscape_sheet
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-205",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='Continuous Streetscape — 60 / 64 / 66 Union Road',
    title_zh='連續街廓立面圖（60 / 64 / 66 號與棟距）',
    regulations=("ADG 3C-1", "Penrith DCP 2014"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-205", ctx.revision, ctx.model.profile)
    draw_streetscape_sheet(p, ctx.model, 'CONTINUOUS UNION ROAD STREETSCAPE — 60 / 64 / 66 UNION ROAD (1:200)', oblique=False)
    return p

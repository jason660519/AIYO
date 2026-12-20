"""A-205: Continuous Streetscape — site and neighbours (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_streetscape_sheet
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-205",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='Continuous Streetscape — {east_no} / {site_no} / {west_no} {street}',
    title_zh='連續街廓立面圖（{east_no} / {site_no} / {west_no} 號與棟距）',
    regulations=("ADG 3C-1", "{dcp}"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-205", ctx.revision, ctx.model.profile)
    draw_streetscape_sheet(p, ctx.model, 'CONTINUOUS {STREET} STREETSCAPE — {east_no} / {site_no} / {west_no} {STREET} (1:200)', oblique=False)
    return p

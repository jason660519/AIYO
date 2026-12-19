"""A-710: Solar Access Analysis — Winter Solstice (18 Units) (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_solar_vent
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-710",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='Solar Access Analysis — Winter Solstice (18 Units)',
    title_zh='冬至日照分析（全棟戶數檢討）',
    regulations=("ADG 4A-1" if True else "ADG 4B-3",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-710", ctx.revision, ctx.model.profile)
    draw_solar_vent(p, ctx.model, 'SOLAR ACCESS ANALYSIS — 21 JUNE WINTER SOLSTICE (ADG 4A-1 >= 70% TARGET*)', 'SOLAR >= 2 HRS (9AM–3PM)', 'ADG 4A-1 >= 70%', 14, is_solar=True)
    return p

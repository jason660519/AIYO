"""A-711: Cross Ventilation Analysis — Natural Airflow (18 Units) (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_solar_vent
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-711",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en='Cross Ventilation Analysis — Natural Airflow (18 Units)',
    title_zh='自然交叉通風分析（全棟戶數檢討）',
    regulations=("ADG 4A-1" if False else "ADG 4B-3",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-711", ctx.revision, ctx.model.profile)
    draw_solar_vent(p, ctx.model, 'NATURAL CROSS VENTILATION ANALYSIS — DUAL-ASPECT PLATE (ADG 4B-3 >= 60% TARGET)', 'CROSS-VENT PATH', 'ADG 4B-3 >= 60%', 14, is_solar=False)
    return p

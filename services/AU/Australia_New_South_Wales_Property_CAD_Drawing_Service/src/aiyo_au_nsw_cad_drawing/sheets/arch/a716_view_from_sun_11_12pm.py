"""A-716: View From The Sun — 11:00 AM / 12:00 PM (21 June) (NTS) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_vfts_sheet
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-716",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=None,
    title_en='View From The Sun — 11:00 AM / 12:00 PM (21 June)',
    title_zh='太陽視角 11:00 / 12:00（冬至）',
    regulations=("ADG 3B-2",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-716", ctx.revision, ctx.model.profile)
    draw_vfts_sheet(p, ctx.model, 'VIEW FROM THE SUN — 21 JUNE 11:00 AM & 12:00 PM', [11, 12])
    return p

"""A-717: View From The Sun — 1:00 PM / 2:00 PM (21 June) (NTS) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.analysis import draw_vfts_sheet
from ...register79 import Sheet79


@register_sheet(
    sheet_id="A-717",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=None,
    title_en='View From The Sun — 1:00 PM / 2:00 PM (21 June)',
    title_zh='太陽視角 13:00 / 14:00（冬至）',
    regulations=("ADG 3B-2",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-717", ctx.revision, ctx.model.profile)
    draw_vfts_sheet(p, ctx.model, 'VIEW FROM THE SUN — 21 JUNE 1:00 PM & 2:00 PM', [13, 14])
    return p

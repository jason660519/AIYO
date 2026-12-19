"""A-013: Site Analysis — Sun, Wind & Environmental Constraints (1:500) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.site import draw_site_context
from ...register79 import M, R, T, Sheet79


@register_sheet(
    sheet_id="A-013",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=500,
    title_en="Site Analysis — Sun, Wind & Environmental Constraints",
    title_zh="基地分析：日照、風向與環境限制",
    regulations=("ADG 4A-1", "ADG 4B-3"),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-013", ctx.revision, m.profile)
    p.banner("ENVIRONMENTAL SITE ANALYSIS — SOLAR PATH, PREVAILING WINDS & ACOUSTIC CORRIDOR")
    p.north(595, 95)
    draw_site_context(p, m, 290, 395, 2.0, show_building=True)
    p.path("M 180 350 Q 307 230 435 350", "none", R, 0.8, "4 2")
    p.txt(307, 255, "WINTER SOLSTICE SUN ARC (NORTH — 33° ALTITUDE @ NOON)", 3.5, R, "middle", True)
    p.path("M 165 390 Q 307 195 450 390", "none", T, 0.7, "6 2")
    p.txt(307, 212, "SUMMER SOLSTICE SUN ARC (79° ALTITUDE @ NOON)", 3.3, T, "middle", True)
    p.line(130, 180, 210, 240, T, 0.9)
    p.txt(128, 175, "NE SUMMER BREEZE", 3.3, T, b=True)
    p.line(480, 440, 400, 390, M, 0.9)
    p.txt(482, 445, "SW WINTER WIND", 3.3, M, b=True)
    p.note("SOLAR OPPORTUNITY", "Rear (North) facade faces Vista St with open solar access; front (South) faces Union Rd. Dual-aspect floor plate enables cross ventilation.")
    p.note("NOISE & MICROCLIMATE", "Union Rd traffic noise buffered via double glazing (EF-09) and recessed bronze-louvered balconies (EF-07). Verify acoustic report at DA.")
    p.key_plan()
    return p

"""A-013: Site Analysis — Sun, Wind & Environmental Constraints (1:500) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.site import draw_site_context
from ...site_frame import DECEMBER, JUNE, rear_sun_text, site_latitude, sun_path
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
    # Street at the bottom is north and east is left, so the winter sun crosses the bottom of the sheet.
    cx, cy, radius = 290 + m.frontage_m, 357, 150
    noon = 90 + site_latitude(m)
    p.polyline([(cx + x * radius, cy + y * radius) for x, y in sun_path(m, JUNE)], R, 0.8, "4 2")
    p.txt(cx, 480, f"WINTER SOLSTICE SUN PATH (FROM NORTH, {noon - JUNE:.0f}° ALTITUDE @ NOON)", 3.5, R, "middle", True)
    p.polyline([(cx + x * radius, cy + y * radius) for x, y in sun_path(m, DECEMBER)], T, 0.7, "6 2")
    p.txt(cx + 100, 240, f"SUMMER SOLSTICE SUN PATH ({noon - DECEMBER:.0f}° ALTITUDE @ NOON)", 3.3, T, "middle", True)
    p.line(110, 490, 180, 440, T, 0.9)
    p.txt(108, 497, "NE SUMMER BREEZE", 3.3, T, b=True)
    p.line(560, 190, 490, 245, M, 0.9)
    p.txt(562, 187, "SW WINTER WIND", 3.3, M, b=True)
    p.note("SOLAR ACCESS", "Front (north) facade faces {street_short} and takes the winter sun. Rear (south) facade faces {rear_short}. " + rear_sun_text(m), R)
    p.note("NOISE & MICROCLIMATE", "{street_short} traffic noise buffered via double glazing (EF-09) and recessed bronze-louvered balconies (EF-07). Verify acoustic report at DA.")
    p.key_plan()
    return p

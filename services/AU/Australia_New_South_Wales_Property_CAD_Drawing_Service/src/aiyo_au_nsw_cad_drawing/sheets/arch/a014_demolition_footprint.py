"""A-014: Existing Retention, Demolition & Historical Footprint (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.site import draw_site_context
from ...register79 import B, R, Sheet79


@register_sheet(
    sheet_id="A-014",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en="Existing Retention, Demolition & Historical Footprint",
    title_zh="既有建築拆除範圍與歷史量體",
    regulations=("Penrith DCP 2014",),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-014", ctx.revision, m.profile)
    p.banner("HISTORICAL FOOTPRINT & DEMOLITION VERIFICATION — NO DEMOLITION AUTHORISED")
    p.north(595, 95)
    draw_site_context(p, m, 240, 445, 5.0, show_building=False)
    for hx, hy, hw, hh, hlbl in (m.profile or {}).get("historical", []):
        rx = 240 + (hx - hw / 2) * 5.0
        ry = 445 - (hy + hh / 2) * 5.0
        p.box(rx, ry, hw * 5.0, hh * 5.0, B, R, 0.55, "3 1.5")
        p.line(rx, ry, rx + hw * 5.0, ry + hh * 5.0, R, 0.4)
        p.line(rx + hw * 5.0, ry, rx, ry + hh * 5.0, R, 0.4)
        p.txt(rx + hw * 2.5, ry - 3, f"DEMO: {hlbl} ({hw:.1f}×{hh:.1f} m)", 3.3, R, "middle", True)
    p.note("DEMOLITION SCOPE", "Historical house and rear shed derived from aerial/R01 context model. Confirm existing clearance, hazmat/asbestos audit & service disconnections prior to site works.", R)
    p.key_plan()
    return p

"""A-011: Existing Survey & Datum Reference (Provisional, 1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.site import draw_site_context
from ...register79 import K, R, Sheet79


@register_sheet(
    sheet_id="A-011",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en="Existing Survey & Datum Reference (Provisional)",
    title_zh="現況測量與基準高程參考（暫定）",
    regulations=("NSW Survey Practice Reg",),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-011", ctx.revision, m.profile)
    p.banner("PROVISIONAL SURVEY GEOMETRY — LOCAL DATUM G = +0.000 m (REGISTERED SURVEY PENDING)", alert=True)
    p.north(595, 95)
    draw_site_context(p, m, 240, 445, 5.0, show_building=False)
    front_w = m.frontage_m * 5.0
    max_y = max(vy for _, vy in m.vertices)
    p.dim(240, 468, 240 + front_w, 468, f"{round(m.frontage_m * 1000):,} mm ({front_w:.1f} mm @ 1:200)")
    p.dim(230, 445, 230, 445 - max_y * 5.0, f"{round(max_y * 1000):,} mm (EAST)")
    for sx, sy, rl in [
        (244, 442, "RL +0.000*"),
        (240 + front_w - 4, 440, "RL +0.521*"),
        (244, 258, "RL +0.150*"),
        (240 + front_w - 4, 255, "RL +0.420*"),
    ]:
        p.circ(sx, sy, 1.5, R, K, 0.3)
        p.txt(sx + 3, sy + 1, rl, 2.9, R, b=True)
    p.ref(240 + front_w / 2, 350, "01", "A-040")
    p.ref(240 + front_w / 2, 385, "02", "A-902")
    p.note("SURVEY HOLD", "Geometry derived from study DXF. Registered surveyor AHD contours, bearings, easements & sewer invert levels are mandatory prior to DA.", R)
    p.note("FRONTAGE OBLIQUITY", "Front boundary rises +0.521 m east-to-west on 64 Union Rd. Verify perpendicular setbacks against registered survey.")
    p.key_plan()
    return p

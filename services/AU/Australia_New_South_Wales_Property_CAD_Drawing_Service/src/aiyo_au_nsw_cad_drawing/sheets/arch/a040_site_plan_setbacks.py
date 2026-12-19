"""A-040: Proposed Site Plan & Setbacks (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.site import draw_site_context
from ...parking import union_parking
from ...register79 import P, R, Sheet79, T


@register_sheet(
    sheet_id="A-040",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en="Proposed Site Plan & Setbacks",
    title_zh="擬建基地配置與前後左右退縮及鄰居棟距圖",
    regulations=("Penrith DCP 2014", "ADG 3F-1"),
)
def render(ctx: SheetContext) -> Sheet79:
    """Render sheet A-040 with setbacks and point-cloud neighbour wall-to-wall callout."""
    m = ctx.model
    rev = ctx.revision
    p = Sheet79("A-040", rev, m.profile)
    p.banner(
        "PROPOSED SITE PLAN & SETBACKS — 1:200 (17.20 m FRONTAGE = 86.0 mm ON A1 PAPER)"
    )
    p.north(595, 95)
    cx, cy = 240, 445
    draw_site_context(p, m, cx, cy, 5.0, show_building=True)
    if m.source.get("study_id") == "APT_9S":
        deck = union_parking(m)
        drive = deck["ground_driveway"]
        for r in (drive["apron"], deck["car_lift"], *deck["jambs"]):
            p.box(
                cx + r["x"] * 5,
                cy - (r["y"] + r["d"]) * 5,
                r["w"] * 5,
                r["d"] * 5,
                "#f7e8d8",
                R,
                0.35,
            )
        p.polyline(
            [(cx + x * 5, cy - y * 5) for x, y in drive["entry_path"]], R, 0.55, "2 1"
        )
        p.note(
            f"{drive['side']} ACCESS / HOLD",
            "Main wall setback 3 m. Vehicle lift jamb 1.525 m from east boundary (60 Union). Paving 2.15 m inside boundary. Entry moved east: POLE01 blocks the west crossover. Confirm survey and setback use.",
            R,
        )
    bx = cx + m.x * 5.0
    by = cy - (m.y + m.depth) * 5.0
    bw = m.w * 5.0  # 56.0 mm
    bh = m.depth * 5.0  # 133.59 mm
    p.dim(cx, cy + 8, cx + 86.0, cy + 8, "17,200 mm (86.0 mm @ 1:200)")
    p.dim(bx, by - 7, bx + bw, by - 7, "11,200 mm (56.0 mm)")
    # Side setbacks placed mid-height cleanly + WebODM point-cloud wall-to-wall neighbour separation
    p.dim(cx, by + bh * 0.72, bx, by + bh * 0.72, "3,000")
    p.dim(bx + bw, by + bh * 0.72, cx + 86.0, by + bh * 0.72, "3,000")
    p.box(cx - 46, cy + 30, 17.2 * 5.0 + 92, 16, P, T, 0.4)
    p.txt(
        cx + 43,
        cy + 36.5,
        "POINT CLOUD WALL-TO-WALL (WebODM 2018, GSD 3.0 cm):  E -> 60 Union 2F Wall = 9.45 m (1F Porch 7.27 m)",
        3.2,
        T,
        "middle",
        True,
    )
    p.txt(
        cx + 43,
        cy + 43.0,
        "W -> 66 Union Main Wall = 6.35 m (East Balcony Edge = 4.80–5.25 m)  •  Lot Fence Span = 17.15 m vs DP 17.20 m",
        3.2,
        R,
        "middle",
        True,
    )
    p.dim(cx - 10, cy, cx - 10, cy - m.y * 5.0, "5,430")
    p.dim(cx - 10, cy - m.y * 5.0, cx - 10, by, "26,718")
    p.dim(cx - 10, by, cx - 10, cy - 38.148 * 5.0, "6,000*")
    p.dim(cx - 56, cy, cx - 56, cy - 38.148 * 5.0, "38,148 mm (EAST LOT)")
    p.ref(bx + bw + 14, by + bh * 0.45, "S01", "A-301")
    p.ref(bx + bw / 2, cy - 12, "E01", "A-201")
    p.ref(bx + bw / 2, by + bh * 0.25, "P01", "A-100")
    p.note(
        "SITE PARAMETERS",
        "Site area 655.9 m² (DP 152527). Frontage 17.20 m rises +0.521 m east-to-west. "
        "East boundary 38.148 m (60 Union), west boundary 38.132 m (66 Union).",
    )
    p.note(
        "MEASURED SCALE CHECK (1:200)",
        "Lot frontage 17.20 m = 86.0 mm on A1 paper. Building width 11.20 m = 56.0 mm on A1 paper. "
        "Verify with 100 mm paper check bar.",
    )
    p.note(
        "POINT CLOUD SEPARATION",
        "Derived from WebODM 01_Block_94 (9.8M pts, 3.0 cm GSD): East wall->60 Union 2F = 9.45 m "
        "(1F porch 7.27 m); West wall->66 Union main wall = 6.35 m (balcony 4.80 m). Verify DP pegs via registered survey.",
        T,
    )
    p.key_plan()
    return p

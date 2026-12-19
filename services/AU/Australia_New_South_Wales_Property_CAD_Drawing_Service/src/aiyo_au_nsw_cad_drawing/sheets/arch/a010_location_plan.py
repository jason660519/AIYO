"""A-010: Location Plan & Walking Network (1:1000) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...register79 import G, K, M, P, R, S, T, W, Sheet79


@register_sheet(
    sheet_id="A-010",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=1000,
    title_en="Location Plan & Walking Network",
    title_zh="區位圖與步行生活圈",
    regulations=("SEPP (Housing) 2021",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-010", ctx.revision, ctx.model.profile)
    p.banner("LOCALITY CONTEXT — PENRITH CBD WALKING CATCHMENT (800 m TOD RADIUS)")
    p.north(595, 95)
    cx, cy = 310, 300
    for r_m, lbl_r in [(100, "100 m"), (200, "200 m")]:
        p.circ(cx, cy, r_m, "none", G, 0.35)
        p.txt(cx + r_m * 0.72, cy - r_m * 0.72, lbl_r, 3.3, M)
    p.box(40, cy + 28, 540, 14, S, G, 0.35)
    p.txt(310, cy + 37, "UNION ROAD (EAST-WEST COLLECTOR)", 4.0, K, "middle", True)
    p.box(40, cy - 88, 540, 11, S, G, 0.35)
    p.txt(310, cy - 80.5, "VISTA STREET (REAR)", 3.5, M, "middle", True)
    p.box(100, 100, 14, 380, S, G, 0.35)
    p.txt(109, 250, "STATION ST", 3.5, M, "middle", rot=-90)
    p.box(500, 100, 14, 380, S, G, 0.35)
    p.txt(509, 250, "WORTH ST", 3.5, M, "middle", rot=-90)
    p.box(cx - 8.6, cy - 10, 17.2, 38.15, R, K, 0.6)
    p.txt(cx, cy + 12, "64 UNION RD", 3.4, W, "middle", True)
    p.line(cx, cy + 35, 107, cy + 35, T, 0.8, "4 2")
    p.line(107, cy + 35, 107, 130, T, 0.8, "4 2")
    p.box(62, 106, 92, 22, P, T, 0.45)
    p.txt(108, 115, "PENRITH STATION", 3.6, T, "middle", True)
    p.txt(108, 122, "~650 m (8 min walk)", 3.1, K, "middle")
    p.box(450, 106, 110, 22, P, T, 0.45)
    p.txt(505, 115, "WESTFIELD PENRITH", 3.6, T, "middle", True)
    p.txt(505, 122, "~500 m (6 min walk)", 3.1, K, "middle")
    p.note("WALKABILITY & TOD", "Site sits within ~650 m walking catchment of Penrith Train Station & Penrith CBD, supporting SEPP Housing in-fill affordable housing bonus pathway.")
    p.note("SURVEY NOTE", "Schematic 1:1000 road alignment from aerial context; verify exact cadastre against NSW Spatial Services SixMaps / registered survey.", R)
    p.key_plan()
    return p

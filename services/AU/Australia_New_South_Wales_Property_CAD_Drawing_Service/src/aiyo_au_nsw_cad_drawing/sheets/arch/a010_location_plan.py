"""A-010: Location Plan & Walking Network (1:1000) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...register79 import G, K, M, P, R, S, T, W, Sheet79


NO_NETWORK = {"cross_streets": [], "walk_to_x": None, "destinations": []}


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
    p.banner("LOCALITY CONTEXT — {SUBURB} {FACT_CENTRE_TYPE} WALKING CATCHMENT (800 m TOD RADIUS)")
    p.north(595, 95)
    cx, cy = 310, 300
    plan = {**NO_NETWORK, **p.profile.get("locality_plan", {})}
    for r_m, lbl_r in [(100, "100 m"), (200, "200 m")]:
        p.circ(cx, cy, r_m, "none", G, 0.35)
        p.txt(cx + r_m * 0.72, cy - r_m * 0.72, lbl_r, 3.3, M)
    p.box(40, cy + 28, 540, 14, S, G, 0.35)
    p.txt(310, cy + 37, "{STREET} ({FACT_STREET_CLASS})", 4.0, K, "middle", True)
    p.box(40, cy - 88, 540, 11, S, G, 0.35)
    p.txt(310, cy - 80.5, "{REAR} (REAR)", 3.5, M, "middle", True)
    for name, x in plan["cross_streets"]:
        p.box(x, 100, 14, 380, S, G, 0.35)
        p.txt(x + 9, 250, name, 3.5, M, "middle", rot=-90)
    p.box(cx - 8.6, cy - 10, 17.2, 38.15, R, K, 0.6)
    p.txt(cx, cy + 12, "{site_no} {STREET_SHORT}", 3.4, W, "middle", True)
    if plan["walk_to_x"]:
        p.line(cx, cy + 35, plan["walk_to_x"], cy + 35, T, 0.8, "4 2")
        p.line(plan["walk_to_x"], cy + 35, plan["walk_to_x"], 130, T, 0.8, "4 2")
    for name, walk, x, w in plan["destinations"]:
        p.box(x, 106, w, 22, P, T, 0.45)
        p.txt(x + w // 2, 115, name, 3.6, T, "middle", True)
        p.txt(x + w // 2, 122, walk, 3.1, K, "middle")
    p.note("WALKABILITY & TOD", "{fact_walkability}")
    p.note("SURVEY NOTE", "Schematic 1:1000 road alignment from aerial context; verify exact cadastre against NSW Spatial Services SixMaps / registered survey.", R)
    p.key_plan()
    return p

"""A-150: Roof Plan — Drainage, Parapet & Overrun (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...register79 import B, K, M, P, R, S, T, W, Sheet79


@register_sheet(
    sheet_id="A-150",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en="Roof Plan — Drainage, Parapet & Overrun",
    title_zh="屋頂平面圖：排水坡度、女兒牆與電梯機房突出物",
    regulations=("NCC 2022 Part F", "AS 3500.3"),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-150", ctx.revision, m.profile)
    p.banner(f"ROOF PLAN (RL +{m.top:.3f} m PARAPET / OVERRUN) — DRAINAGE FALLS & PLANT ZONES")
    p.north(595, 95)
    gx, gy = 140, 145
    gw, gh = 112.0, 267.18
    p.grid_plan(gx, gy, gw, gh)
    p.box(gx, gy, gw, gh, S, K, 0.8)
    p.box(gx, gy + gh - 26, gw, 26, B, R, 0.45, "3 1.5")
    p.txt(gx + gw / 2, gy + gh - 12, "L9 TERRACE BELOW (-2.60 m)", 3.2, R, "middle", True)
    p.box(gx + 3, gy + 3, gw - 6, gh - 32, W, K, 0.35)
    p.line(gx + 3, gy + 3, gx + 56, gy + 52, M, 0.25, "3 1.5")
    p.line(gx + gw - 3, gy + 3, gx + 56, gy + 52, M, 0.25, "3 1.5")
    p.circ(gx + 56, gy + 52, 2.2, T, K)
    p.txt(gx + 56, gy + 60, "RW SUMP 1 (1:100 FALL)", 2.9, T, "middle", True)
    p.line(gx + 3, gy + gh - 29, gx + 56, gy + 205, M, 0.25, "3 1.5")
    p.line(gx + gw - 3, gy + gh - 29, gx + 56, gy + 205, M, 0.25, "3 1.5")
    p.circ(gx + 56, gy + 205, 2.2, T, K)
    p.txt(gx + 56, gy + 214, "RW SUMP 2 (1:100 FALL)", 2.9, T, "middle", True)
    p.box(gx + 16.8, gy + 106.8, 78.4, 53.6, P, R, 0.7)
    p.txt(gx + 56, gy + 131, "CORE LIFT OVERRUN", 3.6, R, "middle", True)
    p.txt(gx + 56, gy + 138, f"RL +{m.top + 1.0:.3f} m", 3.0, K, "middle")
    p.dim(gx, gy - 8, gx + gw, gy - 8, f"{round(m.w * 1000):,} mm")
    p.ref(gx + gw + 18, gy + 133, "D03", "A-503")
    p.ref(gx + gw + 18, gy + 170, "PV", "A-156")
    p.note("HEIGHT HOLD", f"Roof parapet RL +{m.top:.3f} m & core overrun RL +{m.top + 1.0:.3f} m. Confirm LEP bonus height pathway.", R)
    p.note("DRAINAGE & SAFETY", "1:100 minimum falls to dual rainwater sumps with overflow scuppers. Perimeter safety static line & roof access hatch via ST-1.")
    p.key_plan()
    return p

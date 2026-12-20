"""A-301: Longitudinal Section A-A — Through Core & Car Lift (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.elevation import draw_level_datums
from ...register79 import SLAB, B, K, M, P, R, S, Sheet79, T, W


@register_sheet(
    sheet_id="A-301",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en="Longitudinal Section A-A — Through Core & Car Lift",
    title_zh="縱剖面圖 A-A（貫穿雙梯核心筒、汽車升降機與轉移樑）",
    regulations=("NCC 2022 Class 2", "AS 3600"),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-301", ctx.revision, m.profile)
    p.banner("LONGITUDINAL SECTION A-A — THROUGH DUAL-STAIR CORE, CAR LIFT & B1 TRANSFER BEAM (1:100)")
    ox, base_y, k = 115.0, 455.0, 10.0
    w = m.depth * k
    _, cb, _, ch = m.core
    cb_clamped = min(cb, m.depth - ch)
    p.box(ox - 18, base_y, 12, 38, "url(#hatch-earth)", "none")
    p.box(ox + w + 10, base_y, 12, 38, "url(#hatch-earth)", "none")
    p.box(ox - 7, base_y, w + 14.8, 32.0, S, K, 0.75)
    p.box(ox - 7, base_y + 29, w + 14.8, 3.0, SLAB, K, 0.45)
    p.txt(ox + w * 0.5, base_y + 20, "B1 AUTONOMOUS EV PARKING (RL -3.200 m • HEADROOM HOLD)", 3.3, K, "middle", True)
    p.box(ox + cb_clamped * k, base_y - 2, ch * k, 12.0, SLAB, R, 0.7)
    p.box(ox + cb_clamped * k, base_y - 2, ch * k, 12.0, "url(#hatch-conc)", R, 0.4)
    p.txt(ox + (cb_clamped + ch / 2) * k, base_y + 5.5, "1200 RC TRANSFER", 2.5, R, "middle", True)
    last_idx = len(m.levels) - 1
    for idx, lv in enumerate(m.levels):
        y_top = base_y - (lv["elevation_m"] + lv["height_m"]) * k
        h = lv["height_m"] * k
        rec = 1.45 if (idx == last_idx - 1 and last_idx >= 3) else (2.60 if (idx == last_idx and last_idx >= 2) else 0.0)
        rw = max(w - rec * k, k)
        p.box(ox, y_top, rw, h, W, K, 0.55)
        p.box(ox, y_top, rw, 2.5, SLAB, K, 0.4)
        p.box(ox + cb_clamped * k, y_top, ch * k, h, P, K, 0.5)
        p.box(ox + cb_clamped * k + ch * k * 0.28, y_top, ch * k * 0.41, h, W, K, 0.45)
        sx0 = ox + cb_clamped * k + 1.2
        sx1 = ox + cb_clamped * k + ch * k * 0.26
        p.line(sx0, y_top + h, sx1, y_top + h * 0.5, M, 0.4)
        p.line(sx1, y_top + h * 0.5, sx0, y_top, M, 0.4)
        if idx > 0:
            p.line(ox + rw * 0.16, y_top + 2.5, ox + rw * 0.16, y_top + h, M, 0.35)
            p.line(ox + rw - 20, y_top + 2.5, ox + rw - 20, y_top + h, M, 0.35)
    p.box(ox + cb_clamped * k, base_y - (m.top + 1.0) * k, ch * k, 10.0, P, R, 0.65)
    p.box(ox + w - 66, base_y - 28, 62.6, 60.0, B, R, 0.55)
    p.txt(ox + w - 34.7, base_y - 8, "CAR LIFT", 3.1, R, "middle", True)
    p.txt(ox + w - 34.7, base_y + 14, "TO B1", 3.0, R, "middle", True)
    draw_level_datums(p, m, ox, ox + w, base_y, k)
    p.dim(ox, base_y + 44, ox + w, base_y + 44, f"{round(m.depth * 1000):,} mm (BUILDING)")
    p.txt(ox + 20, base_y + 54, "REAR YARD (SOUTH)", 3.4, T, b=True)
    p.txt(ox + w - 20, base_y + 54, "{STREET_SHORT} (NORTH)", 3.4, T, "end", True)
    p.note("STRUCTURAL LOAD PATH", "Steel-framed composite floor plates transfer gravity loads to perimeter columns & central RC core. Core transfers above B1 via 1,200 mm deep RC transfer beam (verify with structural engineer).", R)
    p.note("VERTICAL CIRCULATION", f"Passenger stretcher lift serves G to {m.levels[-1]['id']} with overrun to RL +{m.top + 1.0:.3f} m. Car lift serves Ground Portal to B1 RL -3.200 m.")
    p.key_plan("core")
    return p

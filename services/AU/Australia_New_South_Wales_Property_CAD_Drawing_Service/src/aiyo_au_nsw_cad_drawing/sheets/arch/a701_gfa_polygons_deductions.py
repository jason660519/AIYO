"""A-701: Floor-by-Floor GFA Polygons & Setback Deductions (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...register79 import B, K, M, P, R, T, W, Sheet79


@register_sheet(
    sheet_id="A-701",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en="Floor-by-Floor GFA Polygons & Setback Deductions",
    title_zh="逐層樓地板面積 (GFA) 與退縮扣除檢討",
    regulations=("Penrith LEP 2010 Cl 4.4",),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-701", ctx.revision, m.profile)
    p.banner("R05+ GFA = 2,136.17 m²  /  FSR = 3.257 (vs 2.860 PROVISIONAL CONTROL, DELTA +0.397)  •  SETBACK DEDUCTIONS = -43.74 m²", alert=True)
    for gx_m, lbl_g, rec_m, gfa_v in [
        (48, "L1–L7 TYPICAL PLATE", 0.0, "242.21 m² / floor"),
        (248, "L8 FRONT SETBACK (-1.45 m)", 1.45, "226.55 m² (-15.66 m²)"),
        (448, "L9 PENTHOUSE (-2.60 m)", 2.60, "214.13 m² (-28.08 m²)"),
    ]:
        p.txt(gx_m + 28, 82, lbl_g, 3.6, T, "middle", True)
        p.box(gx_m, 88, 56.0, 133.6, P, T, 0.55)
        p.box(gx_m + 8.4, 88 + 53.4, 39.2, 26.8, W, K, 0.4)
        p.txt(gx_m + 28, 88 + 68, f"CORE -{m.core_area_m2:.2f}", 2.7, M, "middle")
        if rec_m > 0:
            p.box(gx_m, 88 + 133.6 - rec_m * 5, 56.0, rec_m * 5, B, R, 0.5, "3 1.5")
            p.txt(gx_m + 28, 88 + 133.6 - rec_m * 2.5 + 1, f"-{rec_m:.2f} m", 2.8, R, "middle", True)
        p.txt(gx_m + 28, 232, gfa_v, 3.4, K, "middle", True)
    gfa_rows = [
        ["G", "Lobby / Car Lift / Bins", f"{m.plate:.2f}", f"{m.core_area_m2:.2f}", "—", "Excluded (concept)"],
        ["L1–L4 (×4)", "1BR (55) + 2BR (75)", "299.24 ea", "42.02 ea", "0.00", "968.84 (242.21 × 4)"],
        ["L5–L7 (×3)", "2BR (75) + 3BR R05 (95)", "299.24 ea", "42.02 ea", "0.00", "726.63 (242.21 × 3)"],
        ["L8", "2BR + 3BR R05 (-1.45 m)", "299.24", "42.02", "-15.66", "226.55"],
        ["L9", "2BR + 2BR R05 (-2.60 m)", "299.24", "42.02", "-28.08", "214.13"],
        ["TOTAL", f"{m.unit_count} Apartments (G+{len(m.res_levels)})", f"{m.plate * len(m.levels):,.2f}", f"{m.core_area_m2 * len(m.levels):,.2f}", "-43.74", "2,136.17 (FSR 3.257)"],
    ]
    p.table(32, 250, [("LEVEL", 70), ("USE / MIX", 145), ("GROSS (m²)", 78), ("CORE (m²)", 72), ("SETBACK (m²)", 82), ("SCREEN GFA (m²)", 135)], gfa_rows, row_h=11.0)
    p.note("LOCKED METRICS", f"Site {m.area:.1f} m². Model screen GFA = {m.gfa:,.2f} m² (FSR {m.fsr:.3f}). G+9 setback-adjusted screen GFA = 2,136.17 m² (FSR 3.257 vs 2.860 provisional).")
    p.key_plan()
    return p

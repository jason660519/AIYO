"""A-000: Cover Sheet & 79-Sheet Drawing Register (NTS) sheet plugin."""

from __future__ import annotations

from pathlib import Path

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...register79 import B, G, K, M, P, R, S, SHEET_MANIFEST, T, W, Sheet79


@register_sheet(
    sheet_id="A-000",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=None,
    title_en="Cover Sheet & 79-Sheet Drawing Register",
    title_zh="封面與 79 張建築圖目錄",
    regulations=("AS 1100.301",),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    rev = ctx.revision
    p = Sheet79("A-000", rev, m.profile)
    p.txt(24, 62, f"79-SHEET ARCHITECTURAL DRAWING REGISTER  —  REVISION {rev} (CONCEPT REVIEW)", 5.2, T, b=True)
    splits = [(0, 27, 24), (27, 53, 226), (53, 79, 428)]
    row_h = 15.8
    for start, end, col_x in splits:
        p.box(col_x, 68, 196, 9, K)
        p.txt(col_x + 3, 74.2, "NO.", 3.3, W, b=True)
        p.txt(col_x + 24, 74.2, "TITLE & CATEGORY", 3.3, W, b=True)
        p.txt(col_x + 193, 74.2, "SCALE", 3.3, W, "end", True)
        for idx_in_col, (sid, cat, ttl, sc) in enumerate(SHEET_MANIFEST[start:end]):
            ry = 77 + idx_in_col * row_h
            bg = P if sid == "A-000" else (S if idx_in_col % 2 == 1 else W)
            p.box(col_x, ry, 196, row_h, bg, G, 0.2)
            p.txt(col_x + 3, ry + 6.8, sid, 3.4, T, b=True)
            short_ttl = ttl if len(ttl) <= 44 else ttl[:42] + "…"
            p.txt(col_x + 24, ry + 6.5, short_ttl, 3.1, K, b=True)
            p.txt(col_x + 24, ry + 12.2, cat, 2.6, M)
            p.txt(col_x + 193, ry + 8.5, f"1:{sc}" if sc else "NTS", 3.0, M, "end")
            if sid != "A-000":
                p.links.append((col_x, ry, 196, row_h, sid))
    p.txt(24, 514, "Click any drawing row above to jump directly to that sheet. Every sheet links back here via INDEX ↗ in the bottom-right corner.", 3.4, M)
    p.box(24, 520, 600, 12, B, R, 0.35)
    p.txt(30, 527.5, "PHASE 2 PLUGINS: 79 Standalone One-Sheet-Per-File Plugins • Case-Agnostic BuildingModel • Semantic Filenames", 3.4, R, b=True)
    img_path = (ctx.facade_dir / "APT_G9_01_Union_R02.png") if ctx.facade_dir else Path("APT_G9_01_Union_R02.png")
    p.image(img_path, 653, 62, 162, 135)
    p.txt(653, 204, "Blender Facade R02 — Union Road Front (307 DPI)", 3.1, M)
    p.cursor = 216
    p.note(
        "PROJECT SUMMARY",
        f"{m.profile.get('lot', 'Site')} • {m.profile.get('address', 'Study')}. Site {m.area:.1f} m² ({m.frontage_m:.2f} m front). BCA Class 2 residential flat building: G+{len(m.res_levels)} ({m.unit_count} units).",
    )
    p.note(
        "LOCKED CORE METRICS (R04/R07)",
        "GFA 2,136.17 m² (FSR 3.257 vs 2.860 prov.). Setbacks L8 -1.45 m (-15.66 m²) & L9 -2.60 m (-28.08 m²). Roof 31.15 m, Core 32.15 m. B1 box 15.80 × 28.20 m = 445.56 m².",
    )
    p.note(
        "HOLD / NOT FOR ISSUE",
        "Concept review only. Pending: G4 owner go, registered surveyor AHD/true north, FSR/height planning pathway, fire/structural core sign-off & named reviewer.",
        R,
    )
    return p

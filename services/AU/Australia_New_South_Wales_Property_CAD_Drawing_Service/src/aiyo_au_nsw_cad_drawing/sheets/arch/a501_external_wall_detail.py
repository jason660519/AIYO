"""A-501: External Wall & Steel-Framed Slab Edge Detail (1:10) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...register79 import B, BRICK, K, M, P, R, SLAB, T, W, Sheet79


@register_sheet(
    sheet_id="A-501",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=10,
    title_en="External Wall & Steel-Framed Slab Edge Detail",
    title_zh="1:10 外牆與鋼構樓板邊界構造詳圖",
    regulations=("AS 1100.301", "NCC 2022 Part C"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-501", ctx.revision, ctx.model.profile)
    p.banner("1:10 CONSTRUCTION DETAIL — EXTERNAL MASONRY WALL (200 mm = 20.0 mm) & STEEL-FRAMED SLAB EDGE")
    wx, wy = 140.0, 120.0
    p.box(wx, wy, 11.0, 320.0, BRICK, K, 0.6)
    p.box(wx, wy, 11.0, 320.0, "url(#hatch-brick)", K, 0.35)
    p.box(wx + 11.0, wy, 5.0, 320.0, W, K, 0.35)
    p.box(wx + 16.0, wy, 4.0, 320.0, B, K, 0.45)
    p.box(wx + 16.0, wy, 4.0, 320.0, "url(#hatch-insul)", M, 0.25)
    p.dim(wx, wy - 12, wx + 20.0, wy - 12, "200 mm (20.0 mm @ 1:10)")
    p.box(wx + 20.0, wy + 140.0, 9.0, 25.0, SLAB, K, 0.7)
    p.box(wx + 20.0, wy + 140.0, 9.0, 25.0, "url(#hatch-steel)", K, 0.35)
    p.box(wx + 29.0, wy + 140.0, 230.0, 25.0, SLAB, K, 0.65)
    p.box(wx + 29.0, wy + 140.0, 230.0, 25.0, "url(#hatch-conc)", K, 0.35)
    p.dim(wx + 272.0, wy + 140.0, wx + 272.0, wy + 165.0, "250 mm SLAB")
    p.polyline([(wx + 11, wy + 135), (wx + 20, wy + 135), (wx + 20, wy + 142)], R, 0.9)
    p.box(wx + 20.0, wy + 165.0, 14.0, 90.0, P, T, 0.5)
    p.txt(wx + 42, wy + 95, "110 mm RECLAIMED WARM BRICK (EF-01) + 50 mm CAVITY + 40 mm THERMAL LINING = 200 mm", 3.5, K, b=True)
    p.txt(wx + 42, wy + 132, "GALV. STEEL SHELF ANGLE + DPC CAVITY FLASHING + WEEP HOLES @ 1,200 CTS", 3.4, R, b=True)
    p.txt(wx + 42, wy + 154, "250 PFC STRUCTURAL STEEL EDGE BEAM + 250 mm COMPOSITE RC SLAB", 3.5, K, b=True)
    p.txt(wx + 42, wy + 205, "NCC PART C FIRE-RATED SPANDREL (FRL 60/60/60) + ACOUSTIC SEAL", 3.4, T, b=True)
    p.note("1:10 SCALE CHECK", "External wall build-up = 200 mm = 20.0 mm on A1 paper. Slab thickness = 250 mm = 25.0 mm on A1 paper.")
    p.note("STRUCTURAL & FIRE HOLD", "Confirm steel fire protection (intumescent/board), thermal bridging (NCC Section J) & brick tie spacing in CC documentation.", R)
    p.key_plan()
    return p

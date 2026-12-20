"""A-601: Window, Door & Core Opening Schedule (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...register79 import GLASS, K, M, S, T, Sheet79


@register_sheet(
    sheet_id="A-601",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en="Window, Door & Core Opening Schedule",
    title_zh="門窗與核心筒開口明細表",
    regulations=("NCC 2022 Section J", "AS 2047"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-601", ctx.revision, ctx.model.profile)
    p.banner("WINDOW, DOOR & CORE OPENING SCHEDULE (1:50 SCHEMATIC + SPECIFICATION TABLE)")
    p.table(
        28,
        78,
        [("TAG", 32), ("LOCATION", 105), ("W × H (mm)", 68), ("SILL / HEAD", 65), ("GLAZING / FRL / FINISH", 175), ("QTY", 40)],
        [
            ["W01", "North Living / Balcony Slider", "3,000 × 2,400", "0 / 2,400", "EF-08 Black Al + EF-09 Acoustic DG", "18"],
            ["W02", "North Bedroom Fixed/Awning", "1,800 × 2,100", "300 / 2,400", "EF-08 Black Al + EF-09 Low-E DG", "18"],
            ["W03", "South Living / POS Slider", "3,200 × 2,400", "0 / 2,400", "EF-08 Black Al + EF-09 Clear DG", "18"],
            ["W04", "South Bedroom Window", "2,200 × 2,100", "300 / 2,400", "EF-08 Black Al + EF-09 Low-E DG", "22"],
            ["W05", "East/West Side Privacy Window", "1,800 × 1,500", "900 / 2,400", "EF-07 Bronze Privacy Louvers + DG", "32"],
            ["D01", "Ground Residential Entry Auto", "1,800 × 2,400", "0 / 2,400", "Frameless Toughened Glass + Access", "1"],
            ["D02", "Unit Entry Fire Door (Sole Occ)", "920 × 2,100", "0 / 2,100", "Solid Core -/60/30 Self-Closing", "18"],
            ["D03", "Fire Stair ST-1 / ST-2 Doors", "1,020 × 2,100", "0 / 2,100", "Fire-Isolated -/60/30 Panic Bar", "20"],
            ["D04", "Car Lift Portal Roller/Shutter", "3,450 × 2,400", "0 / 2,400", "Rapid Acoustic Mesh Shutter + Interlock", "1"],
            ["D05", "Bin Room / Services Doors", "1,500 × 2,100", "0 / 2,100", "Louvred Steel / FRL -/60/30", "3"],
        ],
        row_h=10.5,
    )
    p.txt(28, 225, "REPRESENTATIVE 1:50 OPENING ELEVATIONS", 4.2, T, b=True)
    for ox, ow, oh, otag, odim in [
        (36, 60, 48, "W01 SLIDER", "3,000 × 2,400"),
        (124, 36, 42, "W02 BED", "1,800 × 2,100"),
        (190, 36, 30, "W05 PRIVACY", "1,800 × 1,500"),
        (256, 18.4, 42, "D02 UNIT", "920 × 2,100"),
        (306, 20.4, 42, "D03 STAIR", "1,020 × 2,100"),
        (360, 69, 48, "D04 CAR LIFT", "3,450 × 2,400"),
    ]:
        oy = 290 - oh
        p.box(ox, oy, ow, oh, GLASS if otag.startswith("W") else S, K, 0.55)
        if otag.startswith("W"):
            p.line(ox + ow / 2, oy, ox + ow / 2, oy + oh, K, 0.4)
        p.txt(ox + ow / 2, 300, otag, 3.3, T, "middle", True)
        p.txt(ox + ow / 2, 307, odim, 2.9, M, "middle")
    p.note("BASIX & ACOUSTICS", "All residential glazing subject to BASIX thermal certificate and {street_short} traffic noise acoustic assessment (U-value & Rw pending).")
    p.key_plan()
    return p

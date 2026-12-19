"""A-001: General Notes, AS 1100 Symbols & Material Key (NTS) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...register79 import B, BRICK, DEEP_SOIL, K, M, P, R, S, SLAB, T, W, Sheet79


@register_sheet(
    sheet_id="A-001",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=None,
    title_en="General Notes, AS 1100 Symbols & Material Key",
    title_zh="總說明、AS 1100 圖例與材料填充索引",
    regulations=("AS 1100.301", "NCC 2022 Class 2"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-001", ctx.revision, ctx.model.profile)
    p.banner("GENERAL ARCHITECTURAL NOTES, AS 1100.301 CONVENTIONS & MATERIAL HATCHING KEY")
    notes_cols = [
        ("01 BASIS OF DOCUMENTATION", [
            "• All dimensions in millimetres (mm); levels in metres (m) to local datum G = +0.000 m.",
            "• Do not scale from drawings; verify all dimensions on site after registered survey.",
            "• Compliant with AS 1100.301 architectural line weights, symbols and material conventions.",
            "• Status: CONCEPT REVIEW ONLY — NOT FOR DA, CC OR CONSTRUCTION.",
        ]),
        ("02 REGULATORY FRAMEWORK (NSW)", [
            "• BCA / NCC 2022 Volume One — Class 2 Residential Flat Building, Type A Construction.",
            "• Effective height ~28.0 m (>25 m): requires dual fire-isolated exits, sprinklers, EWIS.",
            "• SEPP (Housing) 2021 / Apartment Design Guide (ADG) solar, ventilation & separation.",
            "• Penrith LEP 2010 & DCP 2014 — FSR (2.860 prov.) & Height (28.60 m prov.) holds active.",
        ]),
        ("03 DESIGN RESOLUTIONS", [
            "• B1 EV Parking: RC columns, lift jambs, transfer beam & 18-bay vs 15-bay study.",
            "• L5–L8 3BR Unit: Re-planned Bed 3 net width from 2.30 m to 3.05 m (ADG compliant).",
            "• L9 Penthouse: Resolved front dining passage (>=1.35 m) & added rear 11.0 m² POS balcony.",
            "• Core (42.02 m²): Detailed dual fire stairs, stretcher lift & B1 transfer load path.",
        ]),
    ]
    ny = 76
    for hdr, bullets in notes_cols:
        p.box(24, ny, 330, 8, P, T, 0.3)
        p.txt(28, ny + 5.6, hdr, 3.8, T, b=True)
        for bi, btxt in enumerate(bullets):
            p.txt(28, ny + 15 + bi * 7.2, btxt, 3.5, K)
        ny += 48
    p.box(370, 76, 250, 8, K)
    p.txt(375, 81.6, "AS 1100.301 MATERIAL HATCHING & LINE WEIGHT KEY", 3.6, W, b=True)
    hatches = [
        ("Reinforced Concrete (RC)", "url(#hatch-conc)", SLAB),
        ("Masonry / Brick (EF-01/02)", "url(#hatch-brick)", BRICK),
        ("Structural Steel (RHS/PFC)", "url(#hatch-steel)", SLAB),
        ("Thermal / Acoustic Insulation", "url(#hatch-insul)", B),
        ("Excavated Earth / Deep Soil", "url(#hatch-earth)", DEEP_SOIL),
        ("Overshadowing / Solar Mask", "url(#hatch-shadow)", S),
    ]
    for hi, (hname, hpat, hbg) in enumerate(hatches):
        hy = 90 + hi * 22
        p.box(374, hy, 34, 15, hbg, K, 0.4)
        p.box(374, hy, 34, 15, hpat, K, 0.4)
        p.txt(415, hy + 9.5, hname, 3.6, K, b=True)
    p.txt(374, 234, "LINE WEIGHT HIERARCHY (ISO / AS 1100)", 3.8, T, b=True)
    for li, (lw, desc, dash) in enumerate([
        (0.70, "0.70 mm — Cut walls, slabs, structural section", "none"),
        (0.35, "0.35 mm — Elevation outlines, fixtures, furniture", "none"),
        (0.18, "0.18 mm — Dimension lines, hatching, paving", "none"),
        (0.25, "0.25 mm — Structural grid / centre lines", "7 2 1 2"),
        (0.45, "0.45 mm — Setback / control plane / hidden beam", "4 2"),
    ]):
        ly = 244 + li * 13
        p.line(374, ly, 424, ly, K, lw, dash)
        p.txt(430, ly + 1.4, desc, 3.3, K)
    p.table(
        24,
        250,
        [("CODE", 30), ("TERM", 95), ("CODE", 30), ("TERM", 95), ("CODE", 30), ("TERM", 50)],
        [
            ["RL", "Reduced Level (Local Datum)", "FFL", "Finished Floor Level", "GFA", "Gross Floor Area"],
            ["FCL", "Finished Ceiling Level", "FSR", "Floor Space Ratio", "POS", "Private Open Space"],
            ["COS", "Communal Open Space", "ADG", "Apartment Design Guide", "NCC", "National Const. Code"],
            ["DPC", "Damp-Proof Course", "DPM", "Damp-Proof Membrane", "OSD", "On-Site Detention"],
            ["TPZ", "Tree Protection Zone", "SRZ", "Structural Root Zone", "ZOI", "Zone of Influence"],
            ["MGB", "Mobile Garbage Bin (660L)", "EV", "Electric Vehicle", "FHR", "Fire Hose Reel"],
        ],
        row_h=8.5,
    )
    p.note("DOCUMENTATION STANDARD", "All sheets rendered as true vector SVG -> Chrome PDF -> Open PDF Studio A1 landscape (841 × 594 mm) with embedded TrueType fonts and explicit TrimBox.")
    p.note("UNRESOLVED HOLDS", "See A-703 for full delta and hold reconciliation table. Do not issue for DA until survey, FSR/height pathway & consultant sign-offs are closed.", R)
    p.key_plan()
    return p

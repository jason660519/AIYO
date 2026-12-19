"""A-151: B1 Mechanical EV Parking — 18-Bay vs 15-Bay Tolerance Study (1:100)."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.parking import draw_deck
from ...parking import union_parking
from ...register79 import R, Sheet79


@register_sheet(
    sheet_id="A-151",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en="B1 Mechanical EV Parking — 18-Bay vs 15-Bay Tolerance Study",
    title_zh="B1 無人橫移電動車停車 18格 vs 15格容差比較",
    regulations=("AS 2890.1", "Penrith DCP 2014"),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-151", ctx.revision, ctx.model.profile)
    deck = union_parking(ctx.model)
    p.banner(
        "B1 / RL -3.200 m   •   PARKING OPTIONS   /   PERIMETER SUPPORT CONCEPT   •   STRUCTURAL HOLD",
        alert=True,
    )
    p.north(595, 95)
    for x, option in zip((52, 260), deck["options"].values()):
        draw_deck(p, deck, option, x, 99, paths=False)
    p.dim(40, 99, 40, 381, "28,200 mm")
    p.ref(446, 144, "G", "A-100")
    p.ref(446, 176, "B1", "A-152")
    p.ref(446, 208, "TR", "A-310")
    p.table(
        42,
        421,
        [("CONCEPT", 100), ("15 BAYS", 120), ("18 BAYS", 120), ("DESIGN BASIS", 170)],
        [
            [
                "Bay envelope",
                "2.00 × 5.00 m",
                "1.85 × 4.80 m",
                "1.80 × 4.60 m EV, fixed heading",
            ],
            ["Capacity", "15 / 18 units", "18 / 18 units", "No on-site turning"],
            ["B1 excavation", "445.56 m²", "445.56 m²", "250 mm retaining walls"],
        ],
        row_h=10,
    )
    p.note(
        "PLAN CHECK",
        "All other bay envelopes occupied. Rectangular EV swept paths checked against columns, walls and lift jambs. No operating tolerances or vendor clearances assumed.",
    )
    p.note(
        "STRUCTURAL HOLD",
        "Proposed perimeter columns replace the interior grid at B1 only. Transfer design, services and headroom require verification. See A-310.",
        R,
    )
    if ctx.model.source.get("study_id") != "APT_9S":
        p.note("REFERENCE ONLY", "G+9 parking study. Not a layout for this fixture.", R)
    p.key_plan("b1")
    return p

"""A-152: Vehicle Access, Car Lift & Lateral Transfer Paths (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.parking import draw_deck
from ...parking import transfer_deck, uses_transfer_deck
from ...register79 import R, Sheet79


@register_sheet(
    sheet_id="A-152",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en="Vehicle Access, Car Lift & Lateral Transfer Paths",
    title_zh="車輛進出、汽車升降機與橫移搬運軌跡",
    regulations=("AS 2890.1",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-152", ctx.revision, ctx.model.profile)
    deck = transfer_deck(ctx.model)
    p.banner(
        "B1 / RL -3.200 m   •   EV TRANSFER PATHS   /   PERIMETER SUPPORT CONCEPT   •   STRUCTURAL HOLD",
        alert=True,
    )
    p.north(595, 95)
    for x, option in zip((52, 260), deck["options"].values()):
        draw_deck(p, deck, option, x, 99, paths=True)
    p.dim(40, 99, 40, 381, "28,200 mm")
    p.ref(446, 144, "G", "A-100")
    p.ref(446, 176, "B1", "A-151")
    p.ref(446, 208, "TR", "A-310")
    p.table(
        42,
        421,
        [("ROUTE", 100), ("15 BAYS", 120), ("18 BAYS", 120), ("MOVEMENT", 170)],
        [
            ["Teal / first row", "P01", "P01", "Lift to front aisle, lateral shift"],
            ["Red / middle row", "P05", "P06", "Front aisle to middle row"],
            ["Black / rear row", "P10", "P12", "West link to rear aisle"],
        ],
        row_h=10,
    )
    p.note(
        "EV MOVEMENT",
        "{street} to G holding point, then car lift to B1. Fixed heading with lateral travel. Reverse the same path for retrieval.",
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
    if not uses_transfer_deck(ctx.model):
        p.note("REFERENCE ONLY", "G+9 parking study. Not a layout for this fixture.", R)
    p.key_plan("b1")
    return p

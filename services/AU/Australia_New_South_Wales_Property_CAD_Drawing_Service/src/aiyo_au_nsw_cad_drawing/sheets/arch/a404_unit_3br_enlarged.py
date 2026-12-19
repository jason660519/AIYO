"""A-404: Apartment Type 3BR — Re-Planned Bed 3 >= 3.05 m (1:50) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.floorplan import draw_unit_plan
from ...register79 import T, Sheet79


@register_sheet(
    sheet_id="A-404",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en="Apartment Type 3BR — Re-Planned Bed 3 >= 3.05 m",
    title_zh="三房標準戶型 1:50 放大平面（第三臥 ≥ 3.05 m）",
    regulations=("ADG 4D-1", "NCC 2022 Class 2"),
)
def render(ctx: SheetContext) -> Sheet79:
    """Render sheet A-404 showing the re-planned 3BR apartment with Bed 3 net width 3,050 mm."""
    p = Sheet79("A-404", ctx.revision, ctx.model.profile)
    p.banner(
        "R05 RE-PLANNED 3BR UNIT (L5–L8 REAR, 95 m²) — BED 3 WIDTH RESOLVED TO 3,050 mm (WAS 2,300 mm)",
        alert=True,
    )
    p.north(595, 95)
    ux, uy = 62.0, 118.0
    # 1:50 scale: 1 m = 20 mm -> width 11.20 m = 224.0 mm, depth 10.68 m = 213.6 mm
    draw_unit_plan(p, ux, uy + 213.6, 20.0, "3BR_R05", flip_up=True, is_front=False, recess_m=0.0, l9=False)
    p.dim(ux, uy - 10, ux + 224.0, uy - 10, "11,200 mm (224.0 mm @ 1:50)")
    p.dim(ux - 12, uy, ux - 12, uy + 213.6, "10,680 mm")
    p.dim(ux + 4.55 * 20, uy + 224, ux + 7.60 * 20, uy + 224, "BED 3: 3,050 mm (OK)", c=T)
    p.dim(ux + 7.60 * 20, uy + 224, ux + 11.20 * 20, uy + 224, "BED 1: 3,600 mm")
    p.txt(325, 118, "A-404 COMPLIANCE & ROOM SCHEDULE", 4.2, T, b=True)
    p.table(
        325,
        125,
        [("ELEMENT", 78), ("R05 DIMENSION", 78), ("ADG / NCC STATUS", 142)],
        [
            ["Bed 3 Net Width (R05)", "3,050 × 3,300 mm = 10.07 m²", "RESOLVED: +750 mm vs R04 2.30 m conflict (ADG >= 3.0 m)"],
            ["Bed 1 Master", "3,600 × 3,600 mm = 12.96 m²", "Direct North glazing + ensuite"],
            ["Bed 2", "3,600 × 3,300 mm = 11.88 m²", "East highlight + built-in robe"],
            ["Living / Kitchen / Bal", "4.55×7.3 m + 9.6 m² Bal", "Open-plan living + dual bath/laundry wet core"],
        ],
        row_h=11.0,
    )
    p.note(
        "SCALE CHECK (1:50)",
        "Unit plate width 11.20 m = 224.0 mm on A1 paper. Measure with Open PDF Studio 1:50 scale tool.",
    )
    p.note(
        "INTERIOR COORDINATION",
        "Acoustic party walls, wet-area risers & exact stud thicknesses to be confirmed with acoustic & hydraulic consultants at CC.",
    )
    p.key_plan()
    return p

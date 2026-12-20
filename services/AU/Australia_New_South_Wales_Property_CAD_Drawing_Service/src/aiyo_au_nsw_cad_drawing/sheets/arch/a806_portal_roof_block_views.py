"""A-806: Car Lift Portal & Roof Plant / Block Views (NTS) sheet plugin."""

from __future__ import annotations

from pathlib import Path

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...register79 import T, Sheet79


@register_sheet(
    sheet_id="A-806",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=None,
    title_en="Car Lift Portal & Roof Plant / Block Views",
    title_zh="汽車升降機入口、屋頂與街廓鳥瞰渲染",
    regulations=("ADG 3C-1",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-806", ctx.revision, ctx.model.profile)
    p.banner("SECONDARY PERSPECTIVES — CAR LIFT PORTAL, ROOF PLANT & BLOCK MASSING CONTEXT")
    for fname, lbl_v, vx, vy in [
        ("APT_G9_04_Portal_R02.png", "01 / GROUND CAR LIFT PORTAL & ENTRY", 34, 80),
        ("APT_G9_07_Roof_R02.png", "02 / ROOF PARAPET, SETBACKS & OVERRUN", 232, 80),
        ("APT_G9_08_Block_R02.png", "03 / URBAN BLOCK & NEIGHBOUR CONTEXT", 430, 80),
    ]:
        img_path = (ctx.facade_dir / fname) if ctx.facade_dir else Path(fname)
        p.image(img_path, vx, vy, 186, 156)
        p.txt(vx, vy + 165, lbl_v, 3.5, T, b=True)
    p.table(
        34,
        275,
        [("VIEW", 70), ("CAMERA FOCUS", 160), ("KEY ARCHITECTURAL VERIFICATION", 340)],
        [
            ["01 Portal", "{street_short} Ground Entry", "Clear separation between glazed residential lobby and recessed car lift portal"],
            ["02 Roof", "L8/L9 & Core Overrun", "Stepped front terrace (-1.45 m / -2.60 m) reduces visible bulk from {street_short}"],
            ["03 Block", "{street_short} / {rear_short} Block", "Demonstrates transition between {east_no} {street_name} ({east_storeys}F), {site_no} {street_name} (G+9) and {west_no} {street_name} ({west_storeys}F)"],
        ],
        row_h=10.5,
    )
    p.note("RENDER NOTE", "All 3 views sourced from APT_G9_Streetscape_R02.blend. Update 3D model post-survey to confirm true AHD datum and neighbouring roof ridges.")
    p.key_plan()
    return p

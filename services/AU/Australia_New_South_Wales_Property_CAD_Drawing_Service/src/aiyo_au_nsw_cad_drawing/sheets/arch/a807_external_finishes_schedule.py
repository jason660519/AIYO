"""A-807: External Finishes Schedule — EF-01 to EF-09 (NTS) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...register79 import BRICK, BRONZE, DARK_BRICK, G, GLASS, K, R, S, T, WARM_WHITE, Sheet79


@register_sheet(
    sheet_id="A-807",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=None,
    title_en="External Finishes Schedule — EF-01 to EF-09",
    title_zh="外牆材料與色彩表（EF-01 至 EF-09）",
    regulations=("NCC 2022 C2D10",),
)
def render(ctx: SheetContext) -> Sheet79:
    p = Sheet79("A-807", ctx.revision, ctx.model.profile)
    p.banner("EXTERNAL FINISHES & MATERIAL PALETTE — REFERENCE: {FACT_DESIGN_REFERENCE_CREDIT}")
    swatches = [
        ("EF-01", "Reclaimed Warm Brick", BRICK, "Base, street piers & side bays; extruded kiln-fired clay brick"),
        ("EF-02", "Dark Feature Brick", DARK_BRICK, "Ground plinth, portal jambs & recessed reveals"),
        ("EF-03", "Warm White Finish", WARM_WHITE, "Primary balcony portal frame, parapet & upper setback crown"),
        ("EF-04", "Mid-Grey Finish", "#b3bec1", "Balcony soffits, side infill panels & recessed acoustic backs"),
        ("EF-05", "Black / Charcoal", "#2d373d", "Recessed upper shadow boxes & service louvres"),
        ("EF-06", "Light Grey Metal", "#ccd5d7", "Sunhoods, parapet cappings & stormwater flashings"),
        ("EF-07", "Bronze Metal", BRONZE, "Vertical extruded aluminium privacy louvers & lobby portal trim"),
        ("EF-08", "Black Powdercoat", "#212b31", "Window mullions, sliding door frames & 1,000 mm balustrades"),
        ("EF-09", "Double Glazing", GLASS, "Clear Low-E acoustic double glazing (NCC Section J / BASIX)"),
    ]
    for si, (code, name, col, desc_s) in enumerate(swatches):
        sx = 28 + (si % 3) * 200
        sy = 78 + (si // 3) * 145
        p.box(sx, sy, 186, 132, S, G, 0.35)
        p.box(sx, sy, 186, 86, col, K, 0.4)
        p.txt(sx + 8, sy + 102, f"{code} — {name}", 4.1, T, b=True)
        p.txt(sx + 8, sy + 114, desc_s[:46], 3.1, K)
        if len(desc_s) > 46:
            p.txt(sx + 8, sy + 122, desc_s[46:], 3.1, K)
    p.note("VISUAL CONTINUITY", "Matches warm brick tone of {west_no} {street_short} and mitigates height scale against {east_no} {street_short} via stepped L8/L9 warm-white framing.")
    p.note("NON-COMBUSTIBILITY", "All external cladding, insulation & balcony finishes must comply with NCC 2022 Type A non-combustibility requirements (C2D10).", R)
    p.key_plan("front")
    return p

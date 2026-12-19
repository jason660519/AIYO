"""A-702: Communal Open Space, Deep Soil & B1 Excavation Impact (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...parking import union_parking
from ...register79 import DEEP_SOIL, K, R, S, Sheet79, T


@register_sheet(
    sheet_id="A-702",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en="Communal Open Space, Deep Soil & B1 Excavation Impact",
    title_zh="公共開放空間 (COS)、深層土壤與 B1 開挖影響",
    regulations=("ADG 3D-1", "ADG 3E-1"),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-702", ctx.revision, m.profile)
    p.banner(
        "COMMUNAL OPEN SPACE (COS), DEEP SOIL & B1 EXCAVATION IMPACT (445.56 m² OVER 655.9 m² SITE)",
        alert=True,
    )
    p.north(595, 95)
    cx, cy, k = 150.0, 445.0, 5.0
    p.poly([(cx + vx * k, cy - vy * k) for vx, vy in m.vertices], DEEP_SOIL, K, 0.7)
    ex_w = min(15.80, max(m.frontage_m - 1.40, 2.0))
    ex_d = min(28.20, max(v[1] for v in m.vertices) - 5.5)
    p.box(cx + 0.70 * k, cy - (5.50 + ex_d) * k, ex_w * k, ex_d * k, S, R, 0.6, "4 2")
    if m.source.get("study_id") == "APT_9S":
        deck = union_parking(m)
        drive = deck["ground_driveway"]
        for r in (drive["apron"], deck["car_lift"], *deck["jambs"]):
            p.box(
                cx + r["x"] * 5,
                cy - (r["y"] + r["d"]) * 5,
                r["w"] * 5,
                r["d"] * 5,
                "#f7e8d8",
                R,
                0.35,
            )
        p.polyline(
            [(cx + x * 5, cy - y * 5) for x, y in drive["entry_path"]], R, 0.55, "2 1"
        )
        p.note(
            f"{drive['side']} ACCESS / HOLD",
            "Main wall setback 3 m. Vehicle lift jamb 1.525 m from east boundary (60 Union). Paving 2.15 m inside boundary. Entry moved east: POLE01 blocks the west crossover. Confirm survey and setback use.",
            R,
        )
    p.txt(
        cx + (0.70 + ex_w / 2) * k,
        cy - (5.50 + ex_d / 2) * k,
        "OVER B1 EXCAVATION SLAB",
        3.5,
        R,
        "middle",
        True,
    )
    p.txt(
        cx + (0.70 + ex_w / 2) * k,
        cy - (5.50 + ex_d / 2 - 2.1) * k,
        "445.56 m² — NOT DEEP SOIL",
        3.2,
        R,
        "middle",
    )
    p.txt(
        cx + (0.70 + ex_w / 2) * k,
        cy - 35.8 * k,
        "REAR DEEP SOIL (~76 m²)",
        3.2,
        T,
        "middle",
        True,
    )
    p.txt(
        cx + (0.70 + ex_w / 2) * k,
        cy - 2.6 * k,
        "FRONT STRIP • HOLD",
        3.2,
        T,
        "middle",
        True,
    )
    p.table(
        295,
        130,
        [("LANDSCAPE / OPEN SPACE METRIC", 145), ("AREA", 75), ("ADG BENCHMARK", 105)],
        [
            ["Site Area", f"{m.area:.1f} m²", "100%"],
            [
                "B1 Excavation Footprint",
                "445.56 m² (67.9%)",
                "Excludes deep soil above",
            ],
            [
                "Rear Deep Soil Strip (4.45 m)",
                "~76.5 m² (11.7%)",
                f"ADG Min 7% ({m.area * 0.07:.1f} m²) — OK*",
            ],
            [
                "Front Deep Soil Strip (5.5 m)",
                "Recalculate",
                "Deduct crossover and entry paving",
            ],
            [
                "Communal Open Space (COS)",
                "Rear + L9/Roof*",
                f"ADG Min 25% ({m.area * 0.25:.1f} m²) — HOLD",
            ],
        ],
        row_h=11.0,
    )
    p.note(
        "DEEP SOIL & COS HOLD",
        "Expanding B1 to 445.56 m² leaves front/rear strips >7% deep soil, but achieving 25% COS requires rooftop communal terrace or rear yard activation.",
        R,
    )
    p.key_plan("b1")
    return p

"""A-100: Ground Floor Plan — Arrival, Lobby & Car Lift Portal (1:100) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.floorplan import draw_core_detail
from ...parking import union_parking
from ...register79 import DEEP_SOIL, B, K, M, P, R, S, Sheet79, T, W


@register_sheet(
    sheet_id="A-100",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=100,
    title_en="Ground Floor Plan — Arrival, Lobby & Car Lift Portal",
    title_zh="地面層平面圖：大廳、汽車升降機入口與服務區",
    regulations=("AS 1428.1", "NCC 2022 Part D"),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-100", ctx.revision, m.profile)
    p.banner(
        "GROUND LEVEL (FFL +0.000 m): RESIDENTIAL LOBBY, CAR LIFT PORTAL TO B1, BIN ROOM & DUAL-STAIR CORE"
    )
    p.north(595, 95)
    gx, gy = 140, 145
    gw, gh = 112.0, 267.18
    p.grid_plan(gx, gy, gw, gh)
    p.box(gx, gy, gw, gh, W, K, 0.85)
    p.box(gx + 2, gy + 2, 48, 42, S, K, 0.45)
    p.txt(gx + 26, gy + 20, "BIN ROOM", 3.6, K, "middle", True)
    p.txt(gx + 26, gy + 26, "~15.0 m² (6×660L)", 3.0, M, "middle")
    p.box(gx + 54, gy + 2, 56, 42, S, K, 0.45)
    p.txt(gx + 82, gy + 20, "BIKE / SERVICES", 3.6, K, "middle", True)
    p.txt(gx + 82, gy + 26, "22 Rails + MSB/NBN", 3.0, M, "middle")
    p.box(gx + 2, gy + 48, 108, 56, DEEP_SOIL, T, 0.35, "3 1.5")
    p.txt(gx + 56, gy + 76, "REAR COMMUNAL / SERVICE CORRIDOR", 3.4, T, "middle", True)
    draw_core_detail(p, gx, gy + 106.8, 10.0)
    deck = union_parking(ctx.model)
    lift = deck["car_lift"]
    drive = deck["ground_driveway"]
    east = drive["side"] == "EAST"
    # Lobby takes the frontage half the car lift does not use.
    lobby_x = gx + 60 if east else gx + 2
    p.box(lobby_x, gy + 185, 50, 80, P, T, 0.55)
    p.txt(lobby_x + 25, gy + 220, "RESIDENTIAL LOBBY", 3.6, T, "middle", True)
    p.txt(lobby_x + 25, gy + 227, "~25.0 m² • FFL +0.000", 3.0, K, "middle")
    p.txt(lobby_x + 25, gy + 255, "ACCESSIBLE ENTRY (1:20)", 2.9, T, "middle")
    lx = gx + (lift["x"] - m.x) * 10
    ly = gy + gh - (lift["y"] + lift["d"] - m.y) * 10
    mid = lx + lift["w"] * 5
    p.box(lx - 2.5, ly, 39.5, 62.6, B, R, 0.6)
    p.box(lx, ly, 34.5, 62.6, W, R, 0.45, "3 1.5")
    p.txt(mid, ly + 26, "CAR LIFT", 3.4, R, "middle", True)
    p.txt(mid, ly + 34, "3.45 × 6.26 m", 3, K, "middle")
    p.txt(mid, ly + 41, "TO B1", 2.7, R, "middle")
    apron = drive["apron"]
    lane = gx + (drive["x"] - m.x) * 10
    p.box(lane, ly + 62.6, drive["w"] * 10, lift["y"] * 10 + 18, S, K, 0.35)
    p.box(lane, ly + 62.6, apron["w"] * 10, apron["d"] * 10, P, T, 0.45)
    origin = gy + gh + m.y * 10
    p.line(mid, origin + 18, mid, origin - 14, R, 0.55, "2 1")
    p.txt(mid, ly + 78, "EV HOLD", 3, T, "middle", True)
    p.txt(lane + 13.5, ly + 131, "2.70 m", 2.7, K, "middle")
    p.txt(mid, ly + 145, "UNION ROAD", 3.4, T, "middle", True)
    gaps = drive.get("side_gaps_m", {"paving": 2.15, "jamb": 1.525})
    mm = lambda v: f"{round(v * 1000):,}"  # noqa: E731
    if east:
        bx, front_y = gx + (0 - m.x) * 10, origin
        p.line(bx, gy + 162, bx, front_y, R, 0.6, "3 1")
        p.dim(bx, origin - 12, lane, origin - 12, mm(gaps["paving"]))
        p.dim(bx, ly + 23, lx - 2.5, ly + 23, mm(gaps["jamb"]))
    else:
        bx = gx + (m.frontage_m - m.x) * 10
        p.line(bx, gy + 162, bx, origin - 0.521 * 10, R, 0.6, "3 1")
        p.dim(lane + drive["w"] * 10, origin - 12, bx, origin - 12, mm(gaps["paving"]))
        p.dim(lx + 37, ly + 23, bx, ly + 23, mm(gaps["jamb"]))
    side_name = "east boundary (60 Union)" if east else "west boundary (66 Union)"
    p.note(
        f"{drive['side']} ENTRY / HOLD",
        f"3.00 m main wall setback. Paving {gaps['paving']:.2f} m inside {side_name}. Lift jamb {gaps['jamb']:.3f} m from boundary. "
        "Entry moved east 2026-12-20: power pole POLE01 stands in front of the former west entry. Confirm survey, crossover, clearances and setback use.",
        R,
    )
    for cx_c in [gx + 2, gx + 54, gx + 105.5]:
        for cy_c in [gy + 2, gy + 104, gy + 158, gy + 260.5]:
            x = cx_c
            if cy_c > gy + 250 and east and cx_c < gx + 10:
                x = lx + 37
            elif cy_c > gy + 250 and not east and cx_c > gx + 100:
                x = lx - 8
            p.box(x, cy_c, 4.5, 4.5, K)
    p.dim(gx, gy - 8, gx + gw, gy - 8, "11,200 mm (112.0 mm @ 1:100)")
    p.dim(gx - 10, gy, gx - 10, gy + gh, "26,718 mm")
    p.ref(gx + gw + 18, gy + 133, "S01", "A-301")
    p.ref(gx + gw / 2, gy + gh + 16, "E01", "A-201")
    p.ref(gx + 80, gy + 175, "B1", "A-151")
    p.txt(315, 130, "GROUND FLOOR & CORE COMPLIANCE SUMMARY", 4.4, T, b=True)
    p.table(
        315,
        136,
        [("ZONE / ELEMENT", 90), ("AREA / DIM", 62), ("NCC / ADG BASIS & STATUS", 145)],
        [
            [
                "Central Core Box",
                "7.84 × 5.36 m (42.02 m²)",
                "2× Fire Stairs (2.5×5.36) + Stretcher Lift",
            ],
            [
                "Fire Stair 1 & 2",
                "1,000 mm clear flights",
                "NCC >25 m effective height — 2 exits req.",
            ],
            [
                "Passenger Lift",
                "2.20 × 2.30 m shaft",
                "Stretcher compliant + fire-isolated lobby",
            ],
            ["Residential Lobby", "~25.0 m²", "AS 1428.1 level threshold & 1:20 entry"],
            [
                "Car Lift Portal",
                "3.45 × 6.26 m + jambs",
                "Direct vertical drop to B1 RL -3.200 m",
            ],
            [
                "Bin / Waste Room",
                "~15.0 m²",
                "6 × 660L MGBs; kerb collection via Union Rd",
            ],
            [
                "B1 Structural Transfer",
                "1,200 mm RC Transfer",
                "Core walls transfer over B1 bay zone (HOLD)",
            ],
        ],
        row_h=9.5,
    )
    p.note(
        "LEVEL & SCALE",
        "Ground Floor Plan — FFL +0.000 m (local datum). Scale 1:100 on A1 landscape (11.20 m = 112.0 mm).",
    )
    p.note(
        "CORE VERIFICATION HOLD",
        "42.02 m² core layout explicitly shows dual fire-isolated stairs + stretcher lift + risers; fire engineer & structural transfer beam verification still required.",
        R,
    )
    p.key_plan("core")
    return p

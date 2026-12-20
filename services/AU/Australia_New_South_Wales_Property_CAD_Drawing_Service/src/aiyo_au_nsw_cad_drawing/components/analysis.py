"""Reusable unit-study, solar/shadow, height/separation, and site-works components."""

from __future__ import annotations

import math

from ..register79 import DEEP_SOIL, B, G, K, M, P, R, S, Sheet79, T, W
from ..site_frame import june21_sun_vector, shadow_offset, rear_sun_hours, site_latitude, site_rotation
from .floorplan import draw_unit_plan


def draw_unit_study(
    p: Sheet79,
    banner_txt: str,
    kind: str,
    is_rear: bool,
    rec_m: float,
    is_l9: bool,
    rows: list[list[str]],
    alert: bool = False,
    turning_circles: bool = False,
    show_l9_front_mini: bool = False,
) -> None:
    """Render an enlarged 1:50 apartment study sheet (A-401..A-406)."""
    sid = p.view.sheet
    p.banner(banner_txt, alert=alert)
    p.north(595, 95)
    ux, uy = 62.0, 118.0
    draw_unit_plan(
        p,
        ux,
        uy + 213.6,
        20.0,
        kind,
        flip_up=True,
        is_front=(not is_rear),
        recess_m=rec_m,
        l9=is_l9,
    )
    p.dim(ux, uy - 10, ux + 224.0, uy - 10, "11,200 mm (224.0 mm @ 1:50)")
    p.dim(ux - 12, uy, ux - 12, uy + 213.6, "10,680 mm")
    if show_l9_front_mini:
        p.txt(330, 310, "L9 FRONT 2BR (-2.60 m SETBACK & DINING PASS >= 1.35 m) @ 1:100", 3.6, T, b=True)
        draw_unit_plan(p, 330, 430, 10.0, "2BR_L9", flip_up=True, is_front=True, recess_m=2.60, l9=True)
        p.dim(330, 438, 442, 438, "11,200 mm (1:100)")
    if turning_circles:
        for tcx, tcy in [(ux + 55, uy + 110), (ux + 175, uy + 170), (ux + 180, uy + 40)]:
            p.circ(tcx, tcy, 15.4, "none", R, 0.65)
            p.txt(tcx, tcy + 1.2, "Ø1540", 2.9, R, "middle", True)
    p.txt(325, 118, f"{sid} COMPLIANCE & ROOM SCHEDULE", 4.2, T, b=True)
    p.table(325, 125, [("ELEMENT", 78), ("R05 DIMENSION", 78), ("ADG / NCC STATUS", 142)], rows, row_h=11.0)
    p.note("SCALE CHECK (1:50)", "Unit plate width 11.20 m = 224.0 mm on A1 paper. Measure with Open PDF Studio 1:50 scale tool.")
    p.note("INTERIOR COORDINATION", "Acoustic party walls, wet-area risers & exact stud thicknesses to be confirmed with acoustic & hydraulic consultants at CC.")
    p.key_plan()


def draw_solar_vent(
    p: Sheet79,
    m,
    banner_txt: str,
    metric: str,
    target_s: str,
    passed_n: int,
    is_solar: bool,
) -> None:
    """Render stacking solar-access (A-710) or cross-ventilation (A-711) matrix."""
    p.banner(banner_txt)
    res_levels = m.res_levels
    n_res = len(res_levels)
    total_units = m.unit_count
    dark = rear_sun_hours(m) == 0
    p.txt(36, 86, f"{total_units}-UNIT STACKING MATRIX (REAR SOUTH vs FRONT NORTH)", 4.1, T, b=True)
    row_step = min(36.0, 320.0 / max(n_res, 1))
    box_h = max(18.0, row_step - 6.0)
    for li, lv in enumerate(reversed(res_levels)):
        lv_no = n_res - li
        ry = 95 + li * row_step
        p.txt(36, ry + box_h * 0.6, lv["id"], 3.8, K, b=True)
        rear_type = lv["dwellings"][-1][0] if lv["dwellings"] else "UNIT"
        front_type = lv["dwellings"][0][0] if lv["dwellings"] else "UNIT"
        p.box(58, ry, 110, box_h, S if is_solar else DEEP_SOIL, T, 0.45)
        p.txt(113, ry + box_h * 0.42, f"U{lv_no}02 REAR • {rear_type}", 3.3, K, "middle", True)
        p.txt(113, ry + box_h * 0.74, ("SOUTH / NO WINTER SUN" if dark else "SOUTH / VERIFY") if is_solar else "PASS (DUAL-ASPECT)", 2.8, R if is_solar and dark else T, "middle")
        ok_f = lv_no >= max(1, n_res - 4)
        p.box(178, ry, 110, box_h, S if is_solar else (P if ok_f else B), T if ok_f or is_solar else R, 0.45)
        p.txt(233, ry + box_h * 0.42, f"U{lv_no}01 FRONT • {front_type}", 3.3, K, "middle", True)
        p.txt(233, ry + box_h * 0.74, "NORTH / VERIFY" if is_solar else ("PASS (CORNER/UPPER)" if ok_f else "CHECK / SHADED"), 2.8, T if ok_f else R, "middle")
    pct = (passed_n / total_units * 100.0) if total_units else 0.0
    p.table(
        320,
        95,
        [("CRITERION", 110), ("RESULT", 70), ("BENCHMARK", 105)],
        [
            ["Total Apartments", f"{total_units} units", f"L1–L{n_res} ({n_res} res floors)"],
            [metric, "Pending verification" if is_solar else f"{passed_n} / {total_units} ({pct:.1f}%)", target_s],
            ["No Direct Sun (A-710)", (f"{n_res} / {total_units} at rear glazing" if dark else "Pending verification") if is_solar else "N/A", "ADG Max 15% (VERIFY*)"],
            ["True North Status", "Provisional", "Confirm post-survey"],
        ],
        row_h=11.0,
    )
    if is_solar and dark:
        p.note(
            "SOLAR SHORTFALL / HOLD",
            f"{n_res} of {total_units} homes ({n_res / total_units:.0%}) have living areas at the south rear, where the glazing gets no direct sun "
            "from 9 am to 3 pm on 21 June. ADG 4A-1 allows 15% with none. Side windows or a new layout must make up the gap.",
            R,
        )
    p.note("ADG COMPLIANCE NOTE", "{street} is project north. Earlier rear-north solar results are withdrawn. Confirm 3D solar/daylight ray-tracing once registered survey true-north bearing is locked.", R)
    p.key_plan()


def draw_shadow_diagram(
    p: Sheet79,
    m,
    banner_txt: str,
    hour: float,
) -> None:
    east, up, south = june21_sun_vector(hour, site_latitude(m))
    az_deg = math.degrees(math.atan2(east, -south)) % 360
    alt_deg = math.degrees(math.asin(up))
    p.banner(banner_txt + " / SOLAR TIME")
    p.north(595, 95)
    cx, cy = 290.0, 315.0
    k = 2.0
    front_w = m.frontage_m * k
    p.box(70, cy + 4, 480, 28, S, G, 0.35)
    p.txt(310, cy + 20, "{STREET} ({fact_road_reserve})", 3.5, M, "middle", True)
    p.box(cx - 48, cy - 68, 42, 64, S, G, 0.35)
    p.txt(cx - 27, cy - 36, "{east_no} {STREET_NAME}", 3.0, M, "middle")
    p.box(cx + front_w + 6, cy - 68, 42, 64, S, G, 0.35)
    p.txt(cx + front_w + 27, cy - 36, "{west_no} {STREET_NAME}", 3.0, M, "middle")
    bx = cx + m.x * k
    by = cy - (m.y + m.depth) * k
    bw, bh = m.w * k, m.depth * k
    dx, dy = (v * k for v in shadow_offset(m, hour))
    b_pts = [(bx, by), (bx + bw, by), (bx + bw, by + bh), (bx, by + bh)]
    s_pts = [(px + dx, py + dy) for px, py in b_pts]
    if dx >= 0:
        poly_s = [b_pts[0], s_pts[0], s_pts[1], s_pts[2], b_pts[2], b_pts[3]]
    else:
        poly_s = [s_pts[0], s_pts[1], b_pts[1], b_pts[2], b_pts[3], s_pts[3]]
    p.poly(poly_s, "#d4dce0", K, 0.35)
    p.poly(poly_s, "url(#hatch-shadow)", "none")
    p.poly([(cx + vx * k, cy - vy * k) for vx, vy in m.vertices], "none", K, 0.65)
    p.box(bx, by, bw, bh, P, T, 0.65)
    p.txt(bx + bw / 2, by + bh / 2, f"G+{len(m.res_levels)}", 3.6, T, "middle", True)
    p.line(bx + bw / 2 - dx * 0.45, by - dy * 0.45, bx + bw / 2, by, R, 0.9)
    p.txt(bx + bw / 2 - dx * 0.45, by - dy * 0.45 - 4, f"SUN RAY (ALT {alt_deg:.0f}° / AZ {az_deg:+.0f}°)", 3.2, R, "middle", True)
    p.note("SHADOW SCREENING", f"Project north at {abs(site_rotation(m)):.0f}° east of indicative north. Roof envelope only. Bearing and RL pending survey.", R)
    p.key_plan()


def draw_vfts_sheet(
    p: Sheet79,
    m,
    banner_txt: str,
    hours: list[int],
) -> None:
    """Render View From The Sun orthographic projections (A-715..A-718)."""
    p.banner(banner_txt)
    n_floors = len(m.levels)
    for vi, hour in enumerate(hours):
        east, up, south = june21_sun_vector(hour, site_latitude(m))
        az = math.degrees(math.atan2(east,-south))
        valt = math.degrees(math.asin(up))
        vaz = az + site_rotation(m)
        vlbl = f"{hour:02}:00 SOLAR (ALT {valt:.1f}°, AZ {az%360:.1f}°)"
        vx = 40 + vi * 295
        vy = 92
        p.box(vx, vy, 275, 360, S, G, 0.4)
        p.txt(vx + 137.5, vy + 16, vlbl, 4.0, T, "middle", True)
        cx_v, cy_v = vx + 137.5, vy + 240
        shift = -vaz * 1.1
        p.box(cx_v - 90 + shift * 0.4, cy_v - 40, 52, 60, "#dfd5c8", K, 0.4)
        p.txt(cx_v - 64 + shift * 0.4, cy_v + 30, "{east_no} {STREET_NAME}", 2.9, M, "middle")
        p.box(cx_v + 38 + shift * 0.4, cy_v - 55, 56, 75, "#c9a89a", K, 0.4)
        p.txt(cx_v + 66 + shift * 0.4, cy_v + 30, "{west_no} {STREET_NAME}", 2.9, M, "middle")
        h_proj = min(175.0, m.top * 5.6) * math.cos(math.radians(valt))
        w_proj = 54 + abs(math.sin(math.radians(vaz))) * 58
        p.box(cx_v - w_proj / 2, cy_v - h_proj, w_proj, h_proj, P, T, 0.65)
        for fl in range(1, n_floors):
            fy = cy_v - h_proj * (fl / n_floors)
            p.line(cx_v - w_proj / 2, fy, cx_v + w_proj / 2, fy, K, 0.25)
        p.txt(cx_v, cy_v - h_proj - 8, "SUNLIT FACADE AREA (21 JUNE)", 3.1, T, "middle", True)
    p.note("SOLAR ELEVATION PROJECTION", "Indicative view only. No dwelling-level access or duration is verified. Confirm north by survey.")
    p.key_plan()


def draw_height_separation(
    p: Sheet79,
    m,
    banner_txt: str,
    mode: str,
    alert: bool = False,
) -> None:
    """Render height envelope or neighbour separation check (A-720..A-726)."""
    p.banner(banner_txt, alert=alert)
    base_y = 430.0
    if mode in ("ENVELOPE", "HEIGHT", "PENETRATION"):
        ox, w_b, k = 190.0, m.w * 10.0, 9.0
        core_top = max(m.top + 1.0, (m.profile or {}).get("preview_top") or (m.top + 1.0))
        ca, _, cw, _ = m.core
        p.box(ox, base_y - 28.60 * k, w_b, 28.60 * k, "none", R, 0.7, "4 2")
        p.box(ox, base_y - m.top * k, w_b, m.top * k, P, T, 0.55)
        if m.top > 28.60:
            p.box(ox, base_y - m.top * k, w_b, (m.top - 28.60) * k, B, R, 0.6)
            p.txt(ox + w_b / 2, base_y - (28.60 + (m.top - 28.60) * 0.5) * k, f"ROOF +{m.top - 28.60:.2f} m ABOVE 28.60 m", 3.3, R, "middle", True)
        p.box(ox + ca * 10.0, base_y - core_top * k, cw * 10.0, (core_top - m.top) * k, B, R, 0.6)
        p.txt(ox + w_b / 2, base_y - (core_top + 0.45) * k, f"CORE RL +{core_top:.3f}", 3.3, R, "middle", True)
        p.line(ox - 40, base_y, ox + w_b + 60, base_y, K, 0.75)
        p.dim(ox - 18, base_y, ox - 18, base_y - 28.60 * k, "28,600 PROV.")
        p.dim(ox - 34, base_y, ox - 34, base_y - m.top * k, f"{round(m.top * 1000):,} ROOF")
        p.dim(ox + w_b + 16, base_y, ox + w_b + 16, base_y - core_top * k, f"{round(core_top * 1000):,} CORE")
        p.table(
            365,
            140,
            [("HEIGHT ELEMENT", 95), ("RL (m)", 55), ("vs 28.60 m", 55), ("vs 31.20 m", 55)],
            [
                ["Provisional Control", "28.600", "0.00 m", "-2.60 m"],
                ["Proposed Roof Parapet", f"{m.top:.3f}", f"{m.top - 28.60:+.2f} m", f"{m.top - 31.20:+.2f} m"],
                ["Core Lift Overrun", f"{core_top:.3f}", f"{core_top - 28.60:+.2f} m", f"{core_top - 31.20:+.2f} m"],
                ["SEPP Bonus Basis", "31.200*", "24m × 1.3", "Verify LEP"],
            ],
            row_h=10.5,
        )
    else:
        ox, k = 220.0, 5.0
        bw = m.w * k
        p.line(50, base_y, 580, base_y, K, 0.75)
        p.box(ox, base_y - m.top * k, bw, m.top * k, P, T, 0.6)
        p.txt(ox + bw / 2, base_y - m.top * k * 0.5, f"{{site_no}} {{STREET_NAME}} G+{len(m.res_levels)}", 3.6, T, "middle", True)
        h_left = 155 if mode == "FUTURE" else 38.5
        h_right = 155 if mode == "FUTURE" else 64.5
        p.box(ox - 112, base_y - h_left, 65, h_left, S, G if mode != "EAST" else R, 0.55)
        p.txt(ox - 79, base_y - h_left / 2, "{east_no} {STREET_NAME}" + (" (FUTURE)" if mode == "FUTURE" else " ({east_storeys}F H={east_ridge_m}m)"), 3.1, K, "middle", True)
        p.box(ox + bw + 32, base_y - h_right, 65, h_right, S, G if mode != "WEST" else R, 0.55)
        p.txt(ox + bw + 64, base_y - h_right / 2, "{west_no} {STREET_NAME}" + (" (FUTURE)" if mode == "FUTURE" else " ({west_storeys}F H={west_ridge_m}m)"), 3.1, K, "middle", True)
        p.line(ox, base_y - min(90, m.top * k * 0.6), ox - 47, base_y - 38.5, R, 0.6, "3 1.5")
        p.line(ox + bw, base_y - min(90, m.top * k * 0.6), ox + bw + 32, base_y - 64.5, R, 0.6, "3 1.5")
        p.dim(ox - 47, base_y + 14, ox, base_y + 14, "{east_wall_to_wall_mm} mm* (W-to-W)")
        p.dim(ox + bw, base_y + 14, ox + bw + 32, base_y + 14, "{west_wall_to_wall_mm} mm* ({fact_west_balcony_mm} BAL)")
        p.txt(310, 120, "{fact_separation_banner}", 3.5, T, "middle", True)
        p.txt(310, 130, "ADG SEPARATION MITIGATION: WEST WALL SOLID / HIGHLIGHT (>=1.6 m SILL) + EF-07 BRONZE LOUVERS REQUIRED", 3.3, R, "middle", True)
    p.note("PLANNING & ADG HOLD", "Height exceedance and 3.0 m side setbacks require Clause 4.6 / {suburb} LEP amendment confirmation & ADG visual privacy mitigation.", R)
    p.key_plan()


def draw_site_works(
    p: Sheet79,
    m,
    banner_txt: str,
    mode: str,
    desc: str,
    alert: bool = False,
) -> None:
    """Render civil & site-works coordination sheet (A-901..A-907)."""
    sid = p.view.sheet
    p.banner(banner_txt, alert=alert)
    p.north(595, 95)
    if mode == "EXCAV":
        cx, cy, k = 220.0, 445.0, 5.0
        front_w = m.frontage_m * k
        p.poly([(cx + vx * k, cy - vy * k) for vx, vy in m.vertices], W, K, 0.75)
        ex, ey = cx + 0.70 * k, cy - 33.70 * k
        p.box(ex, ey, 79.0, 141.0, B, R, 0.75, "4 2")
        for pi in range(0, 80, 6):
            p.circ(ex + pi, ey, 1.1, K, K, 0.2)
            p.circ(ex + pi, ey + 141, 1.1, K, K, 0.2)
        for pj in range(0, 142, 6):
            p.circ(ex, ey + pj, 1.1, K, K, 0.2)
            p.circ(ex + 79, ey + pj, 1.1, K, K, 0.2)
        p.txt(ex + 39.5, ey + 64, "B1 EXCAVATION BOX (SECANT PILES)", 3.5, R, "middle", True)
        p.txt(ex + 39.5, ey + 72, "15.80 × 28.20 m = 445.56 m²", 3.3, K, "middle", True)
        p.txt(ex + 39.5, ey + 80, "(+165.06 m² vs 9-bay 280.50 m²)", 2.9, M, "middle")
        p.dim(cx, cy + 12, cx + front_w, cy + 12, f"{round(m.frontage_m * 1000):,} mm LOT ({front_w:.1f} mm @ 1:200)")
        p.dim(ex, ey - 8, ex + 79.0, ey - 8, "15,800 mm EXCAVATION")
        p.dim(ex - 10, ey, ex - 10, ey + 141.0, "28,200 mm")
        p.txt(cx - 18, ey + 30, "0.70 m EAST CLEAR", 3.0, R, "end", True)
        p.txt(cx + 104, ey + 30, "0.70 m WEST CLEAR", 3.0, R, b=True)
    else:
        ox, oy = 70.0, 125.0
        p.box(ox, oy, 500, 290, S, G, 0.4)
        p.txt(ox + 250, oy + 18, f"{sid} ENGINEERING COORDINATION DIAGRAM", 4.2, T, "middle", True)
        if mode == "SEWER":
            p.line(ox + 30, oy + 90, ox + 470, oy + 90, K, 0.7)
            p.box(ox + 120, oy + 90, 260, 95, B, R, 0.6)
            p.txt(ox + 250, oy + 135, "B1 BASEMENT / SECANT PILES (RL -3.200 m)", 3.6, R, "middle", True)
            p.circ(ox + 75, oy + 145, 9, T, K, 0.6)
            p.txt(ox + 75, oy + 165, "SEWER MAIN", 3.1, T, "middle", True)
            p.line(ox + 75, oy + 145, ox + 150, oy + 220, R, 0.7, "4 2")
            p.txt(ox + 155, oy + 225, "45° SYDNEY WATER ZOI LINE — PILES FOUNDED BELOW", 3.3, R, b=True)
        elif mode == "KERB":
            p.polyline([(ox + 40, oy + 185), (ox + 120, oy + 185), (ox + 140, oy + 170), (ox + 260, oy + 155), (ox + 320, oy + 165), (ox + 450, oy + 165)], K, 0.9)
            p.txt(ox + 80, oy + 175, "{STREET_SHORT}", 3.3, M, "middle", True)
            p.txt(ox + 260, oy + 145, "FLOOD CREST (+150 mm)", 3.3, R, "middle", True)
            p.txt(ox + 385, oy + 155, "CAR LIFT PORTAL", 3.4, T, "middle", True)
        else:
            p.box(ox + 90, oy + 45, 320, 210, W, K, 0.65)
            p.box(ox + 120, oy + 75, 260, 150, P if mode != "UTIL" else B, T if mode != "UTIL" else R, 0.5)
            p.txt(ox + 250, oy + 152, f"{mode} COORDINATION ZONE — SEE NOTES", 3.8, K, "middle", True)
    p.note("CIVIL / SERVICES BASIS", desc, R if alert else T)
    p.note("CONSULTANT HOLD", "Civil, Geotechnical, Hydraulic, Electrical & Fire Services engineering documentation required prior to DA/CC.", R)
    p.key_plan("b1" if mode == "EXCAV" else "building")

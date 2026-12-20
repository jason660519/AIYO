"""Reusable elevation, section, detail, and render-sheet drawing components."""

from __future__ import annotations

from pathlib import Path

from ..parking import transfer_deck
from ..site_frame import rear_sun_text
from ..register79 import (
    BRICK,
    BRONZE,
    DARK_BRICK,
    GLASS,
    SLAB,
    WARM_WHITE,
    G,
    K,
    M,
    P,
    R,
    S,
    Sheet79,
    T,
    W,
)


def draw_level_datums(
    p: Sheet79,
    m,
    x_left: float,
    x_right: float,
    base_y: float,
    k: float,
) -> None:
    """Draw clean non-overlapping RL datum markers to the right of elevation/section."""
    p.line(x_left - 25, base_y, x_right + 28, base_y, K, 0.75)
    p.txt(x_left - 28, base_y - 2.5, "LOCAL DATUM G = +0.000 m", 3.0, K, "end", True)
    y_b1 = base_y + 3.20 * k
    p.line(x_right + 4, y_b1, x_right + 18, y_b1, M, 0.25, "3 1.5")
    p.txt(x_right + 20, y_b1 + 1.2, "B1  -3.200", 3.0, M, b=True)
    for lv in m.levels:
        y = base_y - lv["elevation_m"] * k
        p.line(x_right + 2, y, x_right + 12, y, G, 0.25)
        dy_lbl = -1.6 if lv["id"] == "G" else 1.1
        p.txt(x_right + 14, y + dy_lbl, f"{lv['id']}  +{lv['elevation_m']:.2f}", 2.8, M)
    top_m = m.top
    core_top = max(top_m + 1.0, (m.profile or {}).get("preview_top") or (top_m + 1.0))
    y_core = base_y - core_top * k
    y_prov = base_y - 28.60 * k
    y_brief = base_y - 31.20 * k
    if top_m >= 20.0:
        p.line(x_left - 18, y_prov, x_right + 52, y_prov, R, 0.55, "4 2")
        p.txt(x_right + 54, y_prov + 1.2, "PROV. 28.60 m", 3.1, R, b=True)
        p.line(x_left - 18, y_brief, x_right + 52, y_brief, T, 0.45, "6 2")
        p.txt(x_right + 54, y_brief - 1.5, f"BRIEF 31.20 m / ROOF {top_m:.2f} m", 3.1, T, b=True)
    p.txt(
        (x_left + x_right) / 2,
        y_core - 4,
        f"CORE OVERRUN RL +{core_top:.3f} m",
        3.2,
        R,
        "middle",
        True,
    )


def draw_short_elevation(
    p: Sheet79,
    m,
    ox: float,
    base_y: float,
    k: float,
    front: bool = True,
) -> None:
    """Draw North (street) or South (rear) elevation dynamically from ``m.levels``."""
    w = m.w * k
    core_top = max(m.top + 1.0, (m.profile or {}).get("preview_top") or (m.top + 1.0))
    p.box(ox - 2.3 * k, base_y, (m.w + 4.6) * k, 3.2 * k, S, M, 0.4, "3 1.5")
    p.txt(ox + w / 2, base_y + 1.8 * k, "B1 EV PARKING (RL -3.200 m)", 3.0, M, "middle")
    ca, _, cw, _ = m.core
    p.box(ox + ca * k, base_y - core_top * k, cw * k, (core_top - m.top) * k, WARM_WHITE, R, 0.5, "3 1.5")
    gh = m.levels[0]["height_m"] * k
    p.box(ox, base_y - gh, w, gh, DARK_BRICK, K, 0.55)
    if front:
        deck = transfer_deck(m)
        lift = deck["car_lift"]
        g0 = 0.55 if deck["ground_driveway"]["side"] == "EAST" else 0.04
        p.box(ox + g0 * w, base_y - gh + 0.3 * k, 0.41 * w, gh - 0.3 * k, GLASS, K, 0.45)
        for mi in range(1, 4):
            mx = ox + (g0 + mi * 0.1025) * w
            p.line(mx, base_y - gh + 0.3 * k, mx, base_y, K, 0.35)
        p.txt(ox + (g0 + 0.21) * w, base_y - 0.9 * k, "LOBBY", 2.8, K, "middle", True)
        lx = ox + (lift["x"] - m.x)*k
        lw = lift["w"]*k
        p.box(lx, base_y-gh+.35*k, lw, gh-.35*k, "#343b3e", K, .5)
        for sl in range(5):
            sy = base_y-gh+(.7+sl*.4)*k
            p.line(lx,sy,lx+lw,sy,G,.25)
        p.txt(lx+lw/2,base_y-.8*k,"CAR LIFT",2.7,W,"middle",True)
    else:
        p.box(ox + 0.09 * w, base_y - gh + 0.4 * k, 0.38 * w, gh - 0.4 * k, SLAB, K, 0.4)
        p.txt(ox + 0.28 * w, base_y - 1.2 * k, "SERVICES", 2.6, K, "middle")
        p.box(ox + 0.55 * w, base_y - gh + 0.4 * k, 0.36 * w, gh - 0.4 * k, GLASS, K, 0.4)
        p.txt(ox + 0.73 * w, base_y - 1.2 * k, "REAR COS", 2.6, K, "middle")
    last_idx = len(m.levels) - 1
    for idx, lv in enumerate(m.levels[1:], start=1):
        y_top = base_y - (lv["elevation_m"] + lv["height_m"]) * k
        h = lv["height_m"] * k
        if front:
            p.box(ox, y_top, 0.48 * w, h, BRICK, K, 0.4)
            p.box(ox, y_top, 0.48 * w, h, "url(#hatch-brick)", K, 0.3)
            for frac in (0.05, 0.27):
                wx = ox + frac * w
                ww = 0.16 * w
                p.box(wx, y_top + 0.55 * k, ww, 2.05 * k, GLASS, K, 0.55)
                p.line(wx + ww / 2, y_top + 0.55 * k, wx + ww / 2, y_top + 2.6 * k, K, 0.3)
            p.box(ox + 0.48 * w, y_top, 0.52 * w, h, WARM_WHITE, K, 0.45)
            p.box(ox + 0.52 * w, y_top + 0.3 * k, 0.44 * w, h - 0.5 * k, "#cfd8da", K, 0.35)
            p.box(ox + 0.84 * w, y_top + 0.3 * k, 0.11 * w, h - 0.5 * k, BRONZE, K, 0.3)
            for li in range(5):
                lx = ox + (0.855 + li * 0.02) * w
                p.line(lx, y_top + 0.3 * k, lx, y_top + h - 0.2 * k, DARK_BRICK, 0.2)
            p.line(ox + 0.52 * w, y_top + h - 1.0 * k, ox + 0.96 * w, y_top + h - 1.0 * k, K, 0.5)
            if idx >= last_idx - 1 and last_idx >= 3:
                p.box(ox, y_top, w, h, "none", R, 0.4, "3 1.5")
        else:
            p.box(ox, y_top, w, h, WARM_WHITE, K, 0.4)
            p.box(ox + 0.04 * w, y_top + 0.35 * k, 0.43 * w, h - 0.55 * k, P if idx == last_idx else "#cfd8da", K, 0.4)
            p.line(ox + 0.04 * w, y_top + h - 1.0 * k, ox + 0.47 * w, y_top + h - 1.0 * k, K, 0.45)
            for frac in (0.52, 0.75):
                p.box(ox + frac * w, y_top + 0.55 * k, 0.19 * w, 2.05 * k, GLASS, K, 0.5)
            if idx == last_idx:
                p.txt(ox + 0.25 * w, y_top + 1.5 * k, "NEW POS", 2.5, T, "middle", True)
    if k >= 8:
        p.txt(ox - 6, base_y - m.top * 0.77 * k, "EF-01 BRICK", 3.0, BRICK, "end", True)
        p.txt(ox - 6, base_y - m.top * 0.58 * k, "EF-03 WHITE", 3.0, M, "end", True)
        p.txt(ox - 6, base_y - m.top * 0.39 * k, "EF-07 BRONZE", 3.0, BRONZE, "end", True)
        p.txt(ox - 6, base_y - m.top * 0.19 * k, "EF-09 D/GLAZE", 3.0, T, "end", True)


def draw_long_elevation(
    p: Sheet79,
    m,
    ox: float,
    base_y: float,
    k: float,
    east: bool = True,
) -> None:
    """Draw East or West long elevation dynamically from ``m.levels``."""
    w = m.depth * k
    core_top = max(m.top + 1.0, (m.profile or {}).get("preview_top") or (m.top + 1.0))
    _, cb, _, ch = m.core
    p.box(ox - 0.7 * k, base_y, (m.depth + 1.482) * k, 3.2 * k, S, M, 0.4, "3 1.5")
    p.txt(ox + w / 2, base_y + 1.8 * k, f"B1 EXCAVATION BOX {m.depth + 1.482:.2f} m (RL -3.200 m)", 3.1, M, "middle")
    p.box(ox + min(cb, m.depth - ch) * k, base_y - core_top * k, ch * k, (core_top - m.top) * k, WARM_WHITE, R, 0.5, "3 1.5")
    gh = m.levels[0]["height_m"] * k
    p.box(ox, base_y - gh, w, gh, DARK_BRICK, K, 0.55)
    last_idx = len(m.levels) - 1
    for idx, lv in enumerate(m.levels[1:], start=1):
        y_top = base_y - (lv["elevation_m"] + lv["height_m"]) * k
        h = lv["height_m"] * k
        rec = 1.45 if (idx == last_idx - 1 and last_idx >= 3) else (2.60 if (idx == last_idx and last_idx >= 2) else 0.0)
        rx = ox + (rec * k if east else 0.0)
        rw = max(w - rec * k, k)
        p.box(rx, y_top, rw, h, BRICK if idx < last_idx - 1 else WARM_WHITE, K, 0.4)
        p.box(ox + min(cb, m.depth - ch) * k, y_top, ch * k, h, SLAB, K, 0.35)
        for frac in (0.12, 0.26, 0.68, 0.82):
            wx = ox + frac * w
            if rx + 0.5 * k < wx < rx + rw - 2.0 * k:
                p.box(wx, y_top + 0.65 * k, 1.8 * k, 1.5 * k, GLASS, K, 0.4)
                for bi in range(4):
                    bx = wx + (0.35 + bi * 0.38) * k
                    p.line(bx, y_top + 0.65 * k, bx, y_top + 2.15 * k, BRONZE, 0.25)
    p.txt(ox, base_y + 18, "{STREET_SHORT} (STREET)" if east else "REAR YARD (SOUTH)", 3.5, T, b=True)
    p.txt(ox + w, base_y + 18, "REAR YARD (SOUTH)" if east else "{STREET_SHORT} (STREET)", 3.5, T, "end", True)


def draw_streetscape_sheet(p: Sheet79, m, banner_txt: str, oblique: bool = False) -> None:
    """Render continuous streetscape elevation A-205 / oblique sightlines A-206."""
    p.banner(banner_txt)
    base_y = 435.0
    k = 5.0
    ox = 260.0
    bw = m.w * k
    # East neighbour, left
    p.box(ox - 95, base_y - 31.5, 48, 31.5, "#dfd5c8", K, 0.45)
    p.poly([(ox - 97, base_y - 31.5), (ox - 71, base_y - 38.5), (ox - 45, base_y - 31.5)], "#a58f7d", K, 0.45)
    p.txt(ox - 71, base_y + 10, "{east_no} {STREET_SHORT} ({east_storeys}F, H={east_ridge_m} m)", 3.0, M, "middle", True)
    p.dim(ox - 47, base_y - 16, ox, base_y - 16, "{east_wall_to_wall_mm} mm*")
    # West neighbour, right
    p.box(ox + bw + 32, base_y - 49.0, 56, 49.0, "#c9a89a", K, 0.45)
    p.poly([(ox + bw + 30, base_y - 49.0), (ox + bw + 60, base_y - 64.5), (ox + bw + 90, base_y - 49.0)], "#704a3d", K, 0.45)
    p.txt(ox + bw + 60, base_y + 10, "{west_no} {STREET_SHORT} ({west_storeys}F, H={west_ridge_m} m)", 3.0, M, "middle", True)
    p.dim(ox + bw, base_y - 24, ox + bw + 32, base_y - 24, "{west_wall_to_wall_mm} mm*")
    draw_short_elevation(p, m, ox, base_y, k, front=True)
    draw_level_datums(p, m, ox - 85, ox + bw + 92, base_y, k)
    if oblique:
        p.line(ox - 95, base_y - 8, ox, base_y - m.top * 0.8 * k, T, 0.55, "4 2")
        p.line(ox - 95, base_y - 8, ox + 10, base_y - m.top * k, R, 0.55, "4 2")
        p.txt(ox - 95, base_y - 12, "PEDESTRIAN EYE (1.6 m)", 3.0, T, b=True)
        p.txt(ox - 45, base_y - 110, "L8 (-1.45 m) & L9 (-2.60 m) RECESSION MITIGATES STREET WALL", 3.2, T, b=True)
    p.dim(ox, base_y + 26, ox + bw, base_y + 26, f"{round(m.w * 1000):,} mm ({bw:.1f} mm @ 1:200)")
    p.note("STREETSCAPE CONTINUITY", "Matches warm brick datum of {west_no} {street_short} and steps back upper levels to moderate height transition next to {east_no} {street_short} townhouses.")
    p.note("HEIGHT CONTROL HOLD", f"Roof parapet {m.top:.2f} m vs provisional 28.60 m control; confirm LEP bonus height pathway.", R)
    p.key_plan("front")


def draw_section_standard(p: Sheet79, m, banner_txt: str, mode: str) -> None:
    """Render standard 1:100 architectural section (A-302..A-304)."""
    p.banner(banner_txt)
    base_y, k = 455.0, 10.0
    ox = 210.0
    w = m.w * k
    p.line(ox - 30, base_y - m.top * k - 24, ox - 30, base_y + 45, R, 0.5, "6 2 1 2")
    p.line(ox + w + 30, base_y - m.top * k - 24, ox + w + 30, base_y + 45, R, 0.5, "6 2 1 2")
    p.txt(ox - 33, base_y - m.top * k - 14, "EAST BOUNDARY ({east_no} {STREET_NAME})", 3.0, R, "end", True)
    p.txt(ox + w + 33, base_y - m.top * k - 14, "WEST BOUNDARY ({west_no} {STREET_NAME})", 3.0, R, b=True)
    p.box(ox - 23, base_y, w + 46, 32.0, S, K, 0.7)
    p.txt(ox + w / 2, base_y + 18, f"B1 EXCAVATION {round((m.w + 4.6) * 1000):,} mm (700 mm FROM BOUNDARIES)", 3.0, R, "middle", True)
    ca, _, cw, _ = m.core
    for idx, lv in enumerate(m.levels):
        y_top = base_y - (lv["elevation_m"] + lv["height_m"]) * k
        h = lv["height_m"] * k
        p.box(ox, y_top, w, h, W, K, 0.55)
        p.box(ox, y_top, w, 2.5, SLAB, K, 0.4)
        if mode == "transverse":
            p.box(ox + ca * k, y_top, cw * k, h, P, K, 0.4)
        elif mode == "balcony" and idx > 0:
            p.box(ox + w * 0.5, y_top + 2.5, w * 0.48, h - 2.5, "#eef6f6", M, 0.3)
            p.line(ox + w - 2, y_top + h - 10, ox + w - 2, y_top + h, BRONZE, 1.0)
        elif mode == "rear" and idx > 0:
            p.box(ox + 2, y_top + 2.5, w * 0.43, h - 2.5, P if idx == len(m.levels) - 1 else S, M, 0.3)
    if mode == "rear":
        p.note("REAR YARD SUN", rear_sun_text(m), R)
    draw_level_datums(p, m, ox - 30, ox + w + 35, base_y, k)
    p.dim(ox - 30, base_y + 42, ox, base_y + 42, "3,000")
    p.dim(ox, base_y + 42, ox + w, base_y + 42, f"{round(m.w * 1000):,} mm")
    p.dim(ox + w, base_y + 42, ox + w + 30, base_y + 42, "3,000")
    if mode == "transverse":
        p.txt(ox - 34, base_y - 45, "TO {east_no} {STREET_NAME} {east_storeys}F WALL: {east_wall_to_wall_m} m* (PC)", 3.0, T, "end", True)
        p.txt(ox + w + 34, base_y - 45, "TO {west_no} {STREET_NAME} WALL: {west_wall_to_wall_m} m* / BAL {west_balcony_m} m*", 3.0, R, b=True)
    p.note("BOUNDARY & SHORING", "700 mm clearance between B1 secant-pile shoring wall and east/west lot boundaries. Geotechnical & neighbour dilapidation report mandatory.", R)
    p.key_plan()


def draw_enlarged_section(
    p: Sheet79,
    banner_txt: str,
    heading: str,
    bands: list[tuple[str, str, str, str]],
    desc: str,
    alert: bool = False,
    key_plan_mode: str = "core",
) -> None:
    """Render enlarged 1:50 banded technical section (A-305..A-310)."""
    p.banner(banner_txt, alert=alert)
    p.txt(60, 92, heading, 4.6, T, b=True)
    sx, sy, sw = 60.0, 108.0, 260.0
    for bi, (blbl, bsub, bfill, bcol) in enumerate(bands):
        by = sy + bi * 78.0
        p.box(sx, by, sw, 66.0, bfill, bcol, 0.65)
        if bfill == SLAB:
            p.box(sx, by, sw, 66.0, "url(#hatch-conc)", bcol, 0.35)
        p.txt(sx + 10, by + 26, blbl, 4.4, bcol, b=True)
        p.txt(sx + 10, by + 40, bsub, 3.6, K)
        p.dim(sx + sw + 16, by, sx + sw + 16, by + 66.0, f"BAND {bi + 1} (1:50)")
    p.dim(sx, sy + 324, sx + sw, sy + 324, "13,000 mm SECTION EXTENT (260 mm @ 1:50)")
    p.box(365, 108, 250, 150, S, G, 0.4)
    p.txt(375, 122, "TECHNICAL VERIFICATION NOTES", 4.0, T, b=True)
    desc = p.fill(desc)
    p.txt(375, 136, desc[:60], 3.4, K)
    if len(desc) > 60:
        p.txt(375, 145, desc[60:120], 3.4, K)
    if len(desc) > 120:
        p.txt(375, 154, desc[120:], 3.4, K)
    p.note("SECTION BASIS (1:50)", desc, R if alert else T)
    p.key_plan(key_plan_mode)


def draw_balcony_or_parapet_detail(
    p: Sheet79,
    banner_txt: str,
    title_d: str,
    items_d: list[tuple[str, str]],
    is_parapet: bool = False,
) -> None:
    """Render 1:10 balcony edge (A-502) or upper setback parapet detail (A-503)."""
    p.banner(banner_txt)
    p.txt(80, 95, title_d, 4.4, T, b=True)
    p.box(100, 260, 280, 25, SLAB, K, 0.7)
    p.box(100, 260, 280, 25, "url(#hatch-conc)", K, 0.35)
    p.box(100, 150, 20, 110, BRICK if is_parapet else WARM_WHITE, K, 0.65)
    if not is_parapet:
        for bi in range(4):
            p.box(104 + bi * 4, 155, 2.5, 95, BRONZE, K, 0.3)
    else:
        p.poly([(98, 150), (122, 146), (122, 153), (98, 153)], SLAB, K, 0.5)
    p.dim(100, 138, 120, 138, "200 mm (20.0 mm @ 1:10)")
    p.dim(392, 260, 392, 285, "250 mm SLAB")
    for ii, (it_h, it_b) in enumerate(items_d):
        iy = 325 + ii * 28
        p.box(80, iy, 520, 22, S if ii % 2 == 0 else W, G, 0.3)
        p.txt(88, iy + 9, it_h, 3.8, T, b=True)
        p.txt(88, iy + 18, it_b, 3.4, K)
    p.note("WATERPROOFING STANDARD", "AS 4654.2 external above-ground waterproofing membranes required. Confirm fall to floor waste / overflow scupper.")
    p.key_plan("front")


def draw_render_sheet(
    p: Sheet79,
    facade_dir: Path | None,
    fname: str,
    caption: str,
    key_plan_mode: str = "front",
) -> None:
    """Render full-bleed perspective visual sheet (A-801..A-805)."""
    img_path = (facade_dir / fname) if facade_dir else Path(fname)
    p.image(img_path, 32, 62, 588, 456)
    p.txt(32, 528, caption + " (1960 × 1640 source render)", 3.4, M)
    p.note("RENDER PROVENANCE", "Source: APT_G9_Streetscape_R02.blend. Eye height ~1.72 m for street views. Neighbours & foliage derived from historical aerial context.")
    p.note("DESIGN INTENT", "Two-bay street facade referencing {fact_design_reference}: warm brick base/bay (EF-01), warm white balcony frame (EF-03), bronze louvers (EF-07) & stepped upper crown.")
    p.key_plan(key_plan_mode)

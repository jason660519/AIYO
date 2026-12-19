"""Reusable floor-plan, core, unit, and operational-plan drawing components."""

from __future__ import annotations

from ..register79 import (
    B,
    DEEP_SOIL,
    G,
    GLASS,
    K,
    M,
    P,
    R,
    S,
    T,
    W,
    Sheet79,
)


def draw_core_detail(p: Sheet79, x: float, y: float, k: float) -> None:
    """Draw detailed 7.84 x 5.36 m (42.02 m²) central core with dual stairs, lift & risers."""
    p.box(x, y, 11.2 * k, 5.36 * k, S, K, 0.45)
    ax = x + 1.68 * k
    p.box(ax, y, 7.84 * k, 5.36 * k, P, K, 0.75)
    for idx, sx in enumerate([ax, ax + 5.34 * k]):
        p.box(sx, y, 2.50 * k, 5.36 * k, W, K, 0.55)
        for step in range(1, 12):
            sy = y + (1.15 + step * 0.28) * k
            p.line(sx, sy, sx + 2.50 * k, sy, M, 0.2)
        p.line(sx + 1.25 * k, y + 1.15 * k, sx + 1.25 * k, y + 4.21 * k, K, 0.45)
        p.line(sx + 0.62 * k, y + 4.55 * k, sx + 0.62 * k, y + 0.85 * k, T, 0.45)
        p.poly(
            [
                (sx + 0.62 * k, y + 0.65 * k),
                (sx + 0.42 * k, y + 1.00 * k),
                (sx + 0.82 * k, y + 1.00 * k),
            ],
            T,
            T,
            0.2,
        )
        p.txt(sx + 1.85 * k, y + 0.85 * k, f"ST-{idx + 1}", 2.7, K, "middle", True)
    lx = ax + 2.82 * k
    ly = y + 0.45 * k
    p.box(lx, ly, 2.20 * k, 2.30 * k, W, K, 0.6)
    p.line(lx, ly, lx + 2.20 * k, ly + 2.30 * k, G, 0.25)
    p.line(lx + 2.20 * k, ly, lx, ly + 2.30 * k, G, 0.25)
    p.txt(lx + 1.10 * k, ly + 1.25 * k, "LIFT", 3.0, K, "middle", True)
    p.box(ax + 2.50 * k, y + 2.75 * k, 2.84 * k, 2.61 * k, P, M, 0.3)
    p.txt(ax + 3.92 * k, y + 4.15 * k, "LOBBY", 2.7, T, "middle", True)
    p.box(x + 0.2 * k, y + 0.5 * k, 1.3 * k, 4.36 * k, B, M, 0.3)
    p.txt(x + 0.85 * k, y + 2.7 * k, "HYD/ELEC", 2.4, R, "middle", rot=-90)
    p.box(x + 9.7 * k, y + 0.5 * k, 1.3 * k, 4.36 * k, B, M, 0.3)
    p.txt(x + 10.35 * k, y + 2.7 * k, "MECH/FHR", 2.4, R, "middle", rot=-90)


def draw_unit_plan(
    p: Sheet79,
    x: float,
    y: float,
    k: float,
    kind: str,
    flip_up: bool = False,
    is_front: bool = False,
    recess_m: float = 0.0,
    l9: bool = False,
) -> None:
    """Draw detailed apartment interior (1BR, 2BR, 3BR_R05, 2BR_L9)."""
    sign = -1.0 if flip_up else 1.0
    reach = 10.678 if not is_front else 10.68

    def X(u: float) -> float:
        return x + u * k

    def Y(v: float) -> float:
        return y + sign * v * k

    def rbox(u: float, v: float, w: float, h: float, fill: str = W, stroke: str = K, lw: float = 0.3, dash: str = "none"):
        p.box(X(u), min(Y(v), Y(v + h)), w * k, h * k, fill, stroke, lw, dash)

    def wall(u1: float, v1: float, u2: float, v2: float, lw: float = 0.7):
        p.line(X(u1), Y(v1), X(u2), Y(v2), K, lw)

    def lbl(u: float, v: float, text: str, sz: float = 2.9, c: str = K, b: bool = True):
        p.txt(X(u), Y(v) + 0.9, text, sz, c, "middle", b)

    rbox(0, 0, 11.2, reach, W, K, 0.8)

    if recess_m > 0 and is_front:
        rbox(0, 0, 11.2, recess_m, B, R, 0.5, "3 1.5")
        lbl(5.6, recess_m * 0.55, f"SETBACK TERRACE -{recess_m:.2f} m (EX-GFA)", 2.8, R)
        v0 = recess_m
    else:
        v0 = 0.0

    if kind == "3BR_R05":
        rbox(0.0, 0.0, 4.55, 2.10, P, T, 0.4)
        lbl(2.28, 1.05, "BAL 9.6 m²", 2.8, T)
        rbox(0.2, 2.10, 4.35, 5.20, W, "none")
        rbox(0.5, 2.7, 2.5, 0.9, S, M, 0.25)
        rbox(1.1, 4.7, 1.6, 1.1, B, M, 0.25)
        lbl(2.3, 4.0, "LIVING / DINING", 2.9, K)
        rbox(0.3, 7.6, 3.6, 2.8, S, G, 0.25)
        rbox(0.3, 9.75, 3.6, 0.65, W, M, 0.25)
        rbox(0.3, 7.6, 0.65, 2.2, W, M, 0.25)
        lbl(2.2, 8.9, "KITCHEN", 2.8, K)
        rbox(4.55, 0.0, 3.05, 3.30, "#eef7f2", T, 0.45)
        rbox(5.05, 0.45, 1.55, 1.95, W, M, 0.25)
        lbl(6.08, 2.65, "BED 3 (3.05m)", 2.7, T)
        rbox(7.60, 0.0, 3.60, 3.60, "#fbf4eb", K, 0.4)
        rbox(8.55, 0.45, 2.00, 1.85, W, M, 0.25)
        lbl(9.40, 2.95, "BED 1 (3.60m)", 2.7, K)
        rbox(7.60, 3.60, 3.60, 3.30, "#fbf4eb", K, 0.4)
        rbox(8.55, 4.05, 1.85, 1.75, W, M, 0.25)
        lbl(9.40, 6.25, "BED 2 (3.60m)", 2.7, K)
        rbox(9.10, 7.10, 2.10, 3.40, S, K, 0.4)
        lbl(10.15, 8.80, "ENS", 2.6, K)
        rbox(6.95, 7.10, 2.15, 3.40, S, K, 0.4)
        lbl(8.02, 8.80, "BATH/LDY", 2.5, K)
        wall(4.55, 0.0, 4.55, 3.30)
        wall(4.55, 3.30, 7.60, 3.30)
        wall(7.60, 0.0, 7.60, 6.90)
        wall(7.60, 3.60, 11.20, 3.60)
        wall(7.60, 6.90, 11.20, 6.90)
        lbl(5.75, 5.4, "3BR REVISED", 3.3, T)
        lbl(5.75, 6.2, "95 m²", 2.8, M, False)
    elif l9 and is_front:
        rbox(0.2, v0, 4.8, 5.4, W, "none")
        rbox(0.5, v0 + 0.5, 2.5, 0.9, S, M, 0.25)
        lbl(2.4, v0 + 2.2, "LIVING", 2.9, K)
        rbox(2.2, v0 + 3.2, 1.5, 1.0, B, M, 0.25)
        lbl(2.9, v0 + 4.7, "DINING (>=1.35m)", 2.6, T)
        rbox(0.3, 8.3, 4.2, 2.2, S, G, 0.25)
        rbox(0.3, 9.85, 4.2, 0.65, W, M, 0.25)
        lbl(2.4, 9.2, "L-KITCHEN", 2.7, K)
        rbox(7.4, v0, 3.8, 3.4, "#fbf4eb", K, 0.4)
        rbox(8.3, v0 + 0.4, 2.0, 1.8, W, M, 0.25)
        lbl(9.3, v0 + 2.8, "BED 1", 2.8, K)
        rbox(7.4, v0 + 3.4, 3.8, 3.2, "#fbf4eb", K, 0.4)
        rbox(8.3, v0 + 3.8, 1.9, 1.7, W, M, 0.25)
        lbl(9.3, v0 + 6.0, "BED 2", 2.8, K)
        rbox(7.4, 9.2, 3.8, 1.4, S, K, 0.35)
        rbox(5.2, 7.6, 2.2, 2.9, S, K, 0.4)
        lbl(6.3, 9.0, "BATH", 2.6, K)
        lbl(5.8, v0 + 2.4, "L9 2BR FRONT", 3.1, T)
    elif l9 and not is_front:
        rbox(0.0, 0.0, 5.00, 2.20, P, T, 0.5)
        lbl(2.50, 1.10, "NEW POS BAL 11.0 m²", 2.7, T)
        rbox(0.5, 2.8, 2.6, 0.9, S, M, 0.25)
        rbox(2.0, 4.8, 1.5, 1.0, B, M, 0.25)
        lbl(2.5, 4.1, "LIVING / DINING", 2.8, K)
        rbox(0.3, 7.7, 3.4, 2.7, S, G, 0.25)
        rbox(0.3, 9.75, 3.4, 0.65, W, M, 0.25)
        lbl(2.0, 8.9, "KITCHEN", 2.7, K)
        rbox(7.5, 0.0, 3.7, 3.6, "#fbf4eb", K, 0.4)
        rbox(8.4, 0.45, 2.0, 1.8, W, M, 0.25)
        lbl(9.35, 2.9, "BED 1", 2.8, K)
        rbox(7.5, 3.6, 3.7, 3.5, "#fbf4eb", K, 0.4)
        rbox(8.4, 4.05, 1.9, 1.75, W, M, 0.25)
        lbl(9.35, 6.4, "BED 2", 2.8, K)
        rbox(7.5, 7.3, 3.7, 3.1, S, K, 0.4)
        lbl(9.35, 8.8, "BATH + ENS", 2.6, K)
        lbl(5.6, 5.4, "L9 2BR REAR", 3.1, T)
    else:
        n = 1 if kind == "1BR" else 2
        bw = 4.0 if n == 1 else 5.0
        bh = 2.0
        rbox(0.0, v0, bw, bh, P, T, 0.4)
        lbl(bw / 2, v0 + bh / 2, f"BAL {int(bw * bh)} m²", 2.7, T)
        rbox(0.5, v0 + bh + 0.5, 2.6, 0.9, S, M, 0.25)
        rbox(3.7, v0 + 4.3, 1.3, 1.8, B, M, 0.25)
        lbl(2.3, v0 + bh + 2.5, "LIVING / DINING", 2.8, K)
        rbox(0.3, 7.6, 3.2, 2.8, S, G, 0.25)
        rbox(0.3, 9.75, 3.2, 0.65, W, M, 0.25)
        lbl(1.9, 8.9, "KITCHEN", 2.7, K)
        for bi in range(n):
            bv = v0 + bi * 3.55
            rbox(7.55, bv, 3.65, 3.50, "#fbf4eb", K, 0.4)
            rbox(8.45, bv + 0.4, 2.0, 1.75, W, M, 0.25)
            lbl(9.35, bv + 2.85, f"BED {bi + 1}", 2.8, K)
        rbox(7.55, 7.6, 3.65, 2.9, S, K, 0.4)
        lbl(9.35, 9.0, "BATH" if n == 1 else "BATH + ENS", 2.6, K)
        lbl(5.5, 8.0, f"{kind} ({55 if n == 1 else 75} m²)", 3.2, T)


def draw_typical_floor(
    p: Sheet79,
    m,
    banner_txt: str,
    rear_kind: str,
    front_kind: str,
    rec_m: float,
    is_l9: bool,
    tbl_rows: list[list[str]],
    unit_ref_tag: str,
    unit_ref_sheet: str,
    alert: bool = False,
) -> None:
    """Render a typical residential floor plate at 1:100."""
    sid = p.view.sheet
    p.banner(banner_txt, alert=alert)
    p.north(595, 95)
    gx, gy = 140, 145
    gw, gh = 112.0, 267.18
    p.grid_plan(gx, gy, gw, gh)
    draw_unit_plan(p, gx, gy, 10.0, rear_kind, flip_up=False, is_front=False, recess_m=0.0, l9=is_l9)
    draw_core_detail(p, gx, gy + 106.8, 10.0)
    draw_unit_plan(p, gx, gy + gh, 10.0, front_kind, flip_up=True, is_front=True, recess_m=rec_m, l9=is_l9)
    p.dim(gx, gy - 8, gx + gw, gy - 8, "11,200 mm (112.0 mm @ 1:100)")
    p.dim(gx - 10, gy, gx - 10, gy + gh, "26,718 mm")
    p.ref(gx + gw + 18, gy + 133, "S01", "A-301")
    p.ref(gx + gw / 2, gy + gh + 16, "E01", "A-201")
    p.ref(gx + gw + 18, gy + 50, unit_ref_tag, unit_ref_sheet)
    p.txt(315, 130, f"{sid} FLOOR SCHEDULE & R05 DESIGN NOTES", 4.4, T, b=True)
    p.table(315, 136, [("UNIT / ZONE", 72), ("TYPE", 52), ("AREA / DIM", 68), ("KEY COMPLIANCE NOTE", 105)], tbl_rows, row_h=10.0)
    p.note("SCALE & ORIENTATION", f"{sid} at 1:100 on A1. Building width 11.20 m = 112.0 mm. Street frontage at bottom; North rear yard at top.")
    p.note("CORE & EGRESS", "Dual fire-isolated stairs (ST-1, ST-2) + fire-isolated stretcher lift within 42.02 m² central core. Confirm fire engineering report.", R)
    p.key_plan()


def draw_operational_plan(
    p: Sheet79,
    m,
    banner_txt: str,
    lbl1: str,
    lbl2: str,
    lbl3: str,
    desc: str,
    mode: str,
) -> None:
    """Render an operational overlay floor plan at 1:100 (A-153..A-156)."""
    p.banner(banner_txt)
    p.north(595, 95)
    gx, gy = 140, 145
    gw, gh = 112.0, 267.18
    p.grid_plan(gx, gy, gw, gh)
    p.box(gx, gy, gw, gh, W, K, 0.75)
    draw_core_detail(p, gx, gy + 106.8, 10.0)
    p.box(gx + 6, gy + 10, 100, 42, P, T, 0.5)
    p.txt(gx + 56, gy + 32, lbl1, 3.3, T, "middle", True)
    p.box(gx + 6, gy + 170, 100, 42, B, R, 0.5)
    p.txt(gx + 56, gy + 192, lbl2, 3.3, R, "middle", True)
    p.box(gx + 6, gy + 220, 100, 40, S, K, 0.45)
    p.txt(gx + 56, gy + 241, lbl3, 3.3, K, "middle", True)
    if mode == "access":
        p.polyline([(gx + 26, gy + gh + 10), (gx + 26, gy + 230), (gx + 56, gy + 150)], T, 1.3, "4 2")
    elif mode == "waste":
        p.polyline([(gx + 26, gy + 30), (gx + 10, gy + 130), (gx + 10, gy + gh + 10)], R, 1.3, "4 2")
    elif mode == "solar":
        for pi in range(6):
            for pj in range(3):
                p.box(gx + 12 + pi * 15, gy + 62 + pj * 12, 13, 9, GLASS, K, 0.3)
    p.dim(gx, gy - 8, gx + gw, gy - 8, f"{round(m.w * 1000):,} mm (1:100)")
    p.dim(gx - 10, gy, gx - 10, gy + gh, f"{round(m.depth * 1000):,} mm")
    p.note("OPERATIONAL DESIGN INTENT", desc)
    p.note("CONSULTANT COORDINATION", "Verify exact service clearances with Access, Waste, ESD/BASIX & Mechanical engineers at DA stage.", R)
    p.key_plan()

"""Reusable site-context drawing helpers."""

from __future__ import annotations

from ..register79 import G, K, M, P, S, T, W, Sheet79


def draw_site_context(
    p: Sheet79,
    m,
    cx: float,
    cy: float,
    scale_px_per_m: float,
    show_building: bool = True,
) -> None:
    """Draw lot boundary, street frontage, and East/West neighbour blocks."""
    k = scale_px_per_m
    front_w = m.frontage_m * k
    max_y = max(vy for _, vy in m.vertices)
    street = m.profile.get("street", "STREET").upper() if m.profile else "STREET"
    rear_street = m.profile.get("rear", "REAR").upper() if m.profile else "REAR"
    east_lbl = f"{m.profile.get('east', 'EAST')} UNION RD (EAST)" if m.profile else "EAST NEIGHBOUR"
    west_lbl = f"{m.profile.get('west', 'WEST')} UNION RD (WEST)" if m.profile else "WEST NEIGHBOUR"
    # Rear direction context at top (SOUTH — toward Vista Street)
    p.txt(
        cx + front_w / 2,
        cy - max_y * k - 5.5,
        f"REAR BOUNDARY (SOUTH — TOWARD {rear_street})",
        3.0,
        M,
        "middle",
        True,
    )
    # Front street carriageway at bottom (NORTH frontage)
    p.box(cx - 55, cy + 4, front_w + 110, 22, S, G, 0.35)
    p.txt(
        cx + front_w / 2,
        cy + 16.5,
        f"{street}  (NORTH FRONTAGE {m.frontage_m:.2f} m — SURVEY PENDING)",
        3.4,
        M,
        "middle",
        True,
    )
    # East neighbour (left on street-at-bottom plan; 60 Union Rd = 5x 2F Townhouses)
    p.box(cx - 46, cy - max_y * k * 0.94, 40, max_y * k * 0.84, S, G, 0.35)
    p.txt(cx - 26, cy - max_y * k * 0.56, east_lbl, 3.1, M, "middle", True)
    p.txt(cx - 26, cy - max_y * k * 0.47, "2F Townhouses", 2.9, M, "middle")
    p.txt(cx - 26, cy - max_y * k * 0.39, "toward Worth St", 2.4, M, "middle")
    # West neighbour (right on street-at-bottom plan; 66 Union Rd = 3F Brick Apt)
    p.box(cx + front_w + 6, cy - max_y * k * 0.94, 40, max_y * k * 0.84, S, G, 0.35)
    p.txt(cx + front_w + 26, cy - max_y * k * 0.54, west_lbl, 3.1, M, "middle", True)
    p.txt(cx + front_w + 26, cy - max_y * k * 0.45, "3F Brick Apt", 2.9, M, "middle")
    # Lot polygon (y increases upward -> cy - y*k)
    lot_pts = [(cx + vx * k, cy - vy * k) for vx, vy in m.vertices]
    p.poly(lot_pts, W, K, 0.7)
    if show_building:
        bx = cx + m.x * k
        by = cy - (m.y + m.depth) * k
        bw = m.w * k
        bh = m.depth * k
        p.box(bx, by, bw, bh, P, T, 0.65)
        ca, cb, cw, ch = m.core
        p.box(bx + ca * k, cy - (m.y + cb + ch) * k, cw * k, ch * k, W, K, 0.45)
        n_res = len(m.res_levels)
        p.txt(bx + bw / 2, by + bh / 2 - 2, f"PROPOSED G+{n_res}", 4.0, T, "middle", True)
        p.txt(bx + bw / 2, by + bh / 2 + 4, f"{m.w:.2f} × {m.depth:.2f} m", 3.2, M, "middle")

"""Frontage-down parking plans at 1:100."""

from ..register79 import DEEP_SOIL, B, K, M, P, R, S, T, W


def draw_deck(p, deck, option, ox, oy, paths=False):
    exc = deck["excavation"]

    def point(x, y):
        return ox + (x - exc["x"]) * 10, oy + (exc["y"] + exc["d"] - y) * 10

    def box(r, fill, stroke=K, weight=0.35):
        p.box(
            *point(r["x"], r["y"] + r["d"]),
            r["w"] * 10,
            r["d"] * 10,
            fill,
            stroke,
            weight,
        )

    p.txt(
        ox + 79,
        oy - 9,
        f"{option['count']} BAYS   /   {option['clearance']}",
        4,
        T,
        "middle",
        True,
    )
    box(exc, S, K, 0.8)
    box(deck["inside_walls"], W)
    for aisle in option["aisles"]:
        box(aisle, DEEP_SOIL, T, 0.18)
    for col in deck["columns"] + deck["jambs"]:
        box(col, K)
    lift = deck["car_lift"]
    box(lift, B, R)
    x, y = point(lift["cx"], lift["cy"])
    p.txt(x, y - 4, "CAR LIFT", 3, R, "middle", True)
    p.txt(x, y + 5, "3.45 × 6.26", 2.4, K, "middle")
    for bay in option["bays"]:
        box(bay, P, T)
        x, y = point(bay["cx"], bay["cy"])
        p.txt(x, y - 5, bay["id"], 2.9, K, "middle", True)
    if paths:
        for row, c in [(1, T), (2, R), (3, K)]:
            bay = next(b for b in option["bays"] if b["row"] == row)
            pts = [point(*xy) for xy in bay["path"]]
            p.polyline(pts, c, 0.85, "3 1")
            p.circ(*pts[-1], 1.6, c, W, 0.3)
    else:
        for a in option["aisles"][:2]:
            p.txt(*point(7, a["cy"]), "LATERAL TRANSFER", 3, T, "middle", True)
    p.txt(
        ox + 79,
        oy + 290,
        "EAST     /     UNION ROAD • PROJECT NORTH     /     WEST",
        3,
        M,
        "middle",
        True,
    )
    p.dim(ox, oy + 298, ox + 158, oy + 298, "15,800 mm")

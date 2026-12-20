"""At-grade EV court for options without a basement, in lot coordinates (metres).

The geometry comes from `design.ground_parking` in the option's design_parameters.json, so
nothing here is tied to one site. Bays open onto one aisle, and a side lane joins it to the street.
"""

import heapq
import math
from itertools import combinations, count

from .parking import centred, inside, overlaps, rect

# AS 2890.1 B85 design car: length, width, wheelbase, rear overhang and kerb turning radius.
# HOLD: traffic engineer to confirm against the current standard.
B85 = {"length": 4.91, "width": 1.87, "wheelbase": 2.8, "rear_overhang": 1.16, "turn_radius": 5.8}


def ground_court(spec: dict) -> dict:
    """Build and statically check the court. Raises ValueError on any clash."""
    r = lambda v: rect(*v)
    court = {
        "lane": r(spec["lane"]),
        "aisle": r(spec["aisle"]),
        "bays": [
            {"id": b["id"], "accessible": bool(b.get("accessible")), "cx": b["rect"][0] + b["rect"][2] / 2,
             "cy": b["rect"][1] + b["rect"][3] / 2, **r(b["rect"])}
            for b in spec["bays"]
        ],
        "shared_zone": r(spec["shared_zone"]) if spec.get("shared_zone") else None,
        "columns": [centred(x, y, s, s) for x, y, s in spec.get("columns", [])],
        "rooms": [{"id": m["id"], "label": m["label"], "use": m["use"], **r(m["rect"])} for m in spec.get("rooms", [])],
        "vehicle": {"w": 1.8, "d": 4.6, "h": 1.55},
        "side": spec.get("side", "EAST"),
    }
    aisle, lane = court["aisle"], court["lane"]
    solids = court["columns"] + court["rooms"]
    drive = [lane, aisle, *court["bays"]] + ([court["shared_zone"]] if court["shared_zone"] else [])
    for s in solids:
        if any(overlaps(s, d) for d in drive):
            raise ValueError(f"{s.get('id', 'column')} stands in the vehicle court")
    bays = court["bays"] + ([court["shared_zone"]] if court["shared_zone"] else [])
    if any(overlaps(a, b) for a, b in combinations(bays, 2)):
        raise ValueError("Bays overlap")
    if any(overlaps(a, b) for a, b in combinations(court["rooms"], 2)):
        raise ValueError("Ground floor rooms overlap")
    for b in court["bays"]:
        if min(abs(b["y"] + b["d"] - aisle["y"]), abs(aisle["y"] + aisle["d"] - b["y"])) > 1e-6:
            raise ValueError(f"{b['id']} does not open onto the aisle")
        if not inside(centred(b["cx"], b["cy"], court["vehicle"]["w"], court["vehicle"]["d"]), b):
            raise ValueError(f"EV does not fit in {b['id']}")
    if lane["y"] + lane["d"] < aisle["y"] - 1e-6 or lane["x"] + lane["w"] < aisle["x"]:
        raise ValueError("Lane does not reach the aisle")
    return court


def _outline(car: dict, margin: float, step: float = 0.35) -> list:
    back, front = -car["rear_overhang"] - margin, car["length"] - car["rear_overhang"] + margin
    half = car["width"] / 2 + margin
    n, m = math.ceil((front - back) / step), math.ceil(2 * half / step)
    side = [(back + (front - back) * i / n, s * half) for i in range(n + 1) for s in (-1, 1)]
    return side + [(x, -half + 2 * half * i / m) for i in range(m + 1) for x in (back, front)]


def plan_manoeuvre(court: dict, bay_id: str, leaving: bool, car: dict = B85, margin: float = 0.1) -> dict | None:
    """Hybrid A* between the lane and a bay, nose-in. Both lane poses face the way of travel.

    Returns the pose list and the number of gear changes, or None when the car cannot make it.
    """
    bay = next(b for b in court["bays"] if b["id"] == bay_id)
    lane, aisle = court["lane"], court["aisle"]
    free = [(q["x"], q["y"], q["x"] + q["w"], q["y"] + q["d"]) for q in (lane, aisle, bay)]
    body = _outline(car, margin)
    radius = math.sqrt(car["turn_radius"] ** 2 - car["wheelbase"] ** 2) - car["width"] / 2

    def clear(x, y, h):
        c, s = math.cos(h), math.sin(h)
        return all(
            any(x0 <= px <= x1 and y0 <= py <= y1 for x0, y0, x1, y1 in free)
            for px, py in ((x + u * c - v * s, y + u * s + v * c) for u, v in body)
        )

    towards_bay = -math.pi / 2 if bay["cy"] < aisle["y"] else math.pi / 2
    mid = car["length"] / 2 - car["rear_overhang"]
    parked = (bay["cx"], bay["cy"] - mid * math.sin(towards_bay), towards_bay)
    lane_x, lane_y = lane["x"] + lane["w"] / 2, aisle["y"] - 6.0
    start = parked if leaving else (lane_x, lane_y, math.pi / 2)
    goal = (lane_x, lane_y, -math.pi / 2) if leaving else parked
    if not clear(*start) or not clear(*goal):
        return None
    wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
    cell = lambda p, g: (round(p[0] / 0.2), round(p[1] / 0.2), round(math.degrees(p[2]) / 6) % 60, g)
    tick, queue, best = count(), [], {cell(start, 0): 0.0}
    heapq.heappush(queue, (0.0, next(tick), 0.0, start, 0, 0, (start,)))
    while queue:
        _, _, cost, pose, gear, changes, path = heapq.heappop(queue)
        if abs(pose[0] - goal[0]) < 0.2 and abs(pose[1] - goal[1]) < 0.4 and abs(wrap(pose[2] - goal[2])) < 0.1:
            return {"poses": [[round(v, 3) for v in p] for p in path], "gear_changes": changes}
        for g in (1, -1):
            for k in (0.0, 1 / radius, -1 / radius, 0.5 / radius, -0.5 / radius):
                x, y, h = pose
                ok = True
                for _ in range(2):
                    h2 = h + g * 0.25 * k
                    x += g * 0.25 * math.cos((h + h2) / 2)
                    y += g * 0.25 * math.sin((h + h2) / 2)
                    h = h2
                    if not clear(x, y, h):
                        ok = False
                        break
                if not ok:
                    continue
                changed = gear not in (0, g)
                total = cost + 0.5 + (2.0 if changed else 0.0)
                key = cell((x, y, h), g)
                if total >= best.get(key, math.inf) - 1e-9:
                    continue
                best[key] = total
                guess = math.hypot(x - goal[0], y - goal[1]) + abs(wrap(h - goal[2])) * radius * 0.5
                heapq.heappush(queue, (total + guess, next(tick), total, (x, y, h), g, changes + changed, (*path, (x, y, h))))
    return None

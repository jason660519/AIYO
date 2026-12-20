"""Concept transfer deck in lot coordinates (metres). No change to the R04 source."""

from itertools import combinations, pairwise

# Default side of the driveway and car lift. The reason for a side is a case fact (`facts.entry_decision`).
DRIVEWAY_SIDE = "EAST"
LOT_FRONTAGE_M = 17.2


def rect(x, y, w, d):
    return {"x": round(x, 4), "y": round(y, 4), "w": w, "d": d}


def centred(cx, cy, w, d):
    return dict(cx=cx, cy=cy, **rect(cx - w / 2, cy - d / 2, w, d))


def overlaps(a, b):
    return all(
        max(a[k], b[k]) < min(a[k] + a[s], b[k] + b[s]) - 1e-6
        for k, s in (("x", "w"), ("y", "d"))
    )


def inside(a, box):
    return all(
        box[k] - 1e-6 <= a[k] and a[k] + a[s] <= box[k] + box[s] + 1e-6
        for k, s in (("x", "w"), ("y", "d"))
    )


def sweep(start, end, car):
    x, y = start
    u, v = end
    if x != u and y != v:
        raise ValueError("EV route requires a turn or diagonal")
    return rect(
        min(x, u) - car["w"] / 2,
        min(y, v) - car["d"] / 2,
        abs(x - u) + car["w"],
        abs(y - v) + car["d"],
    )


def drop_collinear(path):
    """Keep only the turns, so a straight run is one movement without a stop on the way."""
    return [
        p
        for i, p in enumerate(path)
        if i in (0, len(path) - 1)
        or not any(path[i - 1][k] == p[k] == path[i + 1][k] for k in (0, 1))
    ]


def validate_deck(deck):
    lift = deck["car_lift"]
    start = [lift["cx"], lift["cy"]]
    car = deck["vehicle"]
    perimeter = deck["inside_walls"]
    fixed = deck["columns"] + deck["jambs"]
    if not inside(centred(*start, car["w"], car["d"]), lift):
        raise ValueError("EV exceeds lift")
    drive = deck["ground_driveway"]
    entry = drive["entry_path"]
    if (
        len(entry) != 3
        or any(x != lift["cx"] for x, y in entry)
        or any(a[1] >= b[1] for a, b in pairwise(entry))
        or abs(drive["x"] + drive["w"] / 2 - lift["cx"]) > 1e-6
    ):
        raise ValueError("Approach must run straight to the vehicle lift")
    if not inside(centred(*entry[1], car["w"], car["d"]), drive["apron"]):
        raise ValueError("EV does not fit in the holding area")
    if entry[-1] != start or any(
        overlaps(sweep(a, b, car), j) for a, b in pairwise(entry) for j in deck["jambs"]
    ):
        raise ValueError("Ground approach misses lift")
    if car["h"] + deck["transfer_beam_mm"] / 1000 > deck["depth_m"]:
        raise ValueError("EV exceeds transfer clearance")
    for option in deck["options"].values():
        bays = option["bays"]
        objects = fixed + [lift] + bays
        if any(not inside(r, perimeter) for r in objects) or any(
            overlaps(a, b) for a, b in combinations(objects, 2)
        ):
            raise ValueError(f"{option['id']} has a static clash")
        for bay in bays:
            path = bay["path"]
            end = [bay["cx"], bay["cy"]]
            if (
                path[0] != start
                or path[-1] != end
                or not inside(centred(*end, car["w"], car["d"]), bay)
            ):
                raise ValueError(f"Invalid endpoints for {bay['id']}")
            obstacles = fixed + [other for other in bays if other is not bay]
            for a, b in pairwise(path):
                area = sweep(a, b, car)
                if not inside(area, perimeter) or any(
                    overlaps(area, r) for r in obstacles
                ):
                    raise ValueError(f"Blocked route to {bay['id']} at {a} - {b}")


def mirror_x(obj, width):
    """Reflect deck geometry across the lot centreline; the layout was first drawn for the west side."""
    if isinstance(obj, list):
        if len(obj) == 2 and all(isinstance(v, (int, float)) for v in obj):
            return [round(width - obj[0], 4), obj[1]]
        return [mirror_x(v, width) for v in obj]
    if not isinstance(obj, dict):
        return obj
    out = {k: mirror_x(v, width) for k, v in obj.items()}
    if "x" in obj and "w" in obj:
        out["x"] = round(width - obj["x"] - obj["w"], 4)
    for key in ("cx", "center_x"):
        if key in obj:
            out[key] = round(width - obj[key], 4)
    return out


def uses_transfer_deck(model) -> bool:
    """True when the case adopts this basement; on any other case the deck is a reference layout."""
    return (model.profile or {}).get("b1_deck") == "lateral_transfer"


def transfer_deck(model=None, side=DRIVEWAY_SIDE):
    lift = centred(13.7, 8.9, 3.45, 6.26)
    lane_width = 2.7
    lane_x = lift["cx"] - lane_width / 2
    # Perimeter support proposal only. The old interior grid crosses both transfer aisles.
    columns = [
        centred(x, y, 0.45, 0.45)
        for y in (6.05, 33.15)
        for x in (1.25, 4.85, 8.6, 11.25)
    ]
    columns += [
        centred(x, y, 0.45, 0.45) for x in (1.175, 16.025) for y in (14.8, 25.4)
    ]
    aisles = [
        dict(id=f"aisle_{i}", center_y=y, **centred(8.6, y, 14.4, 5.1))
        for i, y in enumerate((14.8, 25.4), 1)
    ]
    deck = {
        "elevation_m": -3.2,
        "depth_m": 3.2,
        "wall_m": 0.25,
        "excavation": dict(area_m2=445.56, **rect(0.7, 5.5, 15.8, 28.2)),
        "inside_walls": rect(0.95, 5.75, 15.3, 27.7),
        "car_lift": lift,
        "columns": columns,
        "jambs": [
            rect(x, lift["y"], 0.25, lift["d"])
            for x in (lift["x"] - 0.25, lift["x"] + lift["w"])
        ],
        "ground_driveway": dict(
            **rect(lane_x, -6.5, lane_width, lift["y"] + 6.5),
            apron=rect(lane_x, 0.55, lane_width, lift["y"] - 0.55),
            side="WEST",
            entry_path=[
                [lift["cx"], -6.5],
                [lift["cx"], 3.05],
                [lift["cx"], lift["cy"]],
            ],
        ),
        "vehicle": {"w": 1.8, "d": 4.6, "h": 1.55},
        "transfer_beam_mm": 1200,
        "aisles": aisles,
        "options": {},
        "status": "Perimeter columns & transfer structure pending engineering review",
    }
    for n, w, d, rows in (
        (
            15,
            2.0,
            5.0,
            [
                # One 2.25 m grid whose last line is the lift centreline, so the
                # EV leaves the lift and drives the spine without a side shift.
                [2.45, 4.7, 6.95, 9.2],
                [2.45, 4.7, 6.95, 9.2, 11.45],
                [2.45, 4.7, 6.95, 9.2, 11.45, 13.7],
            ],
        ),
        (
            18,
            1.85,
            4.8,
            [
                [2.4, 4.4, 6.4, 8.4, 10.4],
                [2.4, 4.4, 6.4, 8.4, 10.61, 12.75],
                [2.4, 4.4, 6.4, 8.4, 10.61, 12.75, 14.8],
            ],
        ),
    ):
        spine = rows[-1][-1]
        key = "option_b_15" if n == 15 else "option_a_18"
        bays = []
        for row, (y, xs) in enumerate(zip((8.9, 20.1, 30.4), rows), 1):
            for x in xs:
                path = [[lift["cx"], lift["cy"]], [lift["cx"], aisles[0]["cy"]]]
                if row == 3:
                    if spine != lift["cx"]:
                        path.append([spine, aisles[0]["cy"]])
                    path.append([spine, aisles[1]["cy"]])
                if path[-1][0] != x:
                    path.append([x, path[-1][1]])
                path.append([x, y])
                bays.append(
                    dict(
                        id=f"P{len(bays) + 1:02}",
                        row=row,
                        path=drop_collinear(path),
                        **centred(x, y, w, d),
                    )
                )
        deck["options"][key] = {
            "id": key,
            "label": f"{n} bays · concept",
            "count": len(bays),
            "status": "CONCEPT",
            "bays": bays,
            "clearance": f"{w:.2f} × {d:.2f} m bay",
            "aisles": aisles
            + [dict(id="spine", center_x=spine, **centred(spine, 20.1, 2.08, 5.5))],
        }
    if side == "EAST":
        deck = mirror_x(deck, LOT_FRONTAGE_M)
        deck["ground_driveway"]["side"] = "EAST"
    if model is not None and uses_transfer_deck(model):
        check_boundary(deck, model.vertices)
    validate_deck(deck)
    return deck


def check_boundary(deck, vertices):
    """Check the convex lot. Only the road crossover may extend beyond the north frontage."""
    front, west = vertices[:2]
    drive = deck["ground_driveway"]
    car = deck["vehicle"]
    if drive["side"] == "EAST":
        edges = {
            "paving": min(r["x"] for r in (drive, drive["apron"])),
            "car": min(x for x, y in drive["entry_path"]) - car["w"] / 2,
            "jamb": min(j["x"] for j in deck["jambs"]),
        }
        drive["side_gaps_m"] = {name: round(x - front[0], 3) for name, x in edges.items()}
    else:
        edges = {
            "paving": max(r["x"] + r["w"] for r in (drive, drive["apron"])),
            "car": max(x for x, y in drive["entry_path"]) + car["w"] / 2,
            "jamb": max(j["x"] + j["w"] for j in deck["jambs"]),
        }
        drive["side_gaps_m"] = {name: round(west[0] - x, 3) for name, x in edges.items()}
    if min(drive["side_gaps_m"].values()) < 0.3:
        raise ValueError(f"{drive['side'].title()} boundary buffer breached")
    entry = drive["entry_path"]
    footprints = [(deck["excavation"], False), (drive["apron"], False), (drive, True)]
    footprints.extend(
        (sweep(a, b, car), i == 0) for i, (a, b) in enumerate(pairwise(entry))
    )
    for r, crossover in footprints:
        for x in (r["x"], r["x"] + r["w"]):
            line = front[1] + (west[1] - front[1]) * (x - front[0]) / (
                west[0] - front[0]
            )
            for y in (r["y"], r["y"] + r["d"]):
                if y < line and not crossover:
                    raise ValueError("On-site footprint crosses frontage")
                for (ax, ay), (bx, by) in pairwise([*vertices, front]):
                    if (bx - ax) * (max(y, line) - ay) - (by - ay) * (x - ax) < -1e-6:
                        raise ValueError("Parking footprint outside parcel")

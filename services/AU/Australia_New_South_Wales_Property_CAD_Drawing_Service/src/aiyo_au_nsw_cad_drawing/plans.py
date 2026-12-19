from aiyo_au_shared.as1100 import plan_level

from .paper import B, G, K, M, P, Page, R, S, T, W


def site(m, rev):
    p = Page("040", "Site & historical footprint", 200, rev, m.profile)
    p.north(600, 103)
    for j, x in enumerate([210, 476]):
        y = 164
        p.txt(
            x - 135,
            93,
            ["01    /    HISTORICAL OVERLAY", "02    /    PROPOSED FOOTPRINT"][j],
            6,
            T,
            b=True,
        )
        p.box(x - 169, y - 41, 245, 34, S)
        p.txt(x - 43, y - 20, m.profile["street"].upper(), 5, M, "middle", True)
        p.poly([(x - a * 5, y + b * 5) for a, b in m.vertices], W, K, 0.65)
        p.box(x - 159, y + 37, 57, 120, S, G)
        p.txt(x - 130, y + 102, m.profile["west"], 6, M, "middle")
        for k in range(5):
            p.box(x + 20, y + 30 + k * 31, 48, 29, S, G)
        p.txt(x + 44, y + 108, m.profile["east"], 6, M, "middle")
        if j:
            a = x - 71
            b = y + m.y * 5
            p.box(a, b, m.w * 5, m.depth * 5, P, T, 0.65)
            p.box(a + 8.4, b + 53.4, 39.2, 26.8, T)
            p.txt(x - 43, b + 68, "CORE", 3.8, W, "middle", True)
            p.txt(x - 43, b + 36, "G + 9", 6, T, "middle", True)
            p.dim(x - 86, b - 7, a, b - 7, "3000")
            p.dim(a + 56, b - 7, x, b - 7, "3000")
            p.dim(a, b + 144, a + 56, b + 144, "11200")
            p.dim(x + 9, y, x + 9, b, "5430")
            p.dim(x + 9, b, x + 9, b + m.depth * 5, "26718")
            p.dim(x + 9, b + m.depth * 5, x + 9, y + 190.74, "6000*")
            p.ref(x - 43, 414, "01", "101")
        else:
            for cx, cy, w, h, label in m.profile["historical"]:
                a = x - (cx + w / 2) * 5
                b = y + (cy - h / 2) * 5
                p.box(a, b, w * 5, h * 5, B, R)
                p.line(a, b, a + w * 5, b + h * 5, R)
                p.line(a + w * 5, b, a, b + h * 5, R)
                p.txt(x - cx * 5, b - 3, label, 3.8, R, "middle")
        p.dim(x - 86, y + 211, x, y + 211, "17200   /   X span")
        p.txt(
            x - 43,
            456,
            [
                "Historical structures   /   verify removal",
                m.profile["lot"] + "    /    655.9 m²",
            ][j],
            5,
            K,
            "middle",
            True,
        )
    p.note(
        "01   /   Setting out",
        "Lot polygon from the R01 yield study. Street at top. Local x runs right to left, y towards rear. North is approximate from the historical context model.",
    )
    p.note(
        "02   /   Historical only",
        "Crosses identify old house and shed from the R01 context model. Confirm current clearance and services. No demolition is authorised.",
        R,
    )
    p.note(
        "03   /   Setback test",
        "Front offset 5430 from the local origin allows for the oblique frontage. Rear 6000* uses the shallowest vertex. Verify perpendicular distances against survey.",
    )
    p.note(
        "04   /   Datum pending",
        "Ground = +0.000 local. Obtain boundary bearings, levels, contours, easements and survey benchmark before setting out.",
    )
    p.note(
        "05   /   Neighbours",
        "West and east neighbours are indicative context only. Check sight lines, privacy, side openings and separation.",
    )
    return p


def core(p, x, y, k):
    p.box(x, y, 11.2 * k, 5.36 * k, S, K, 0.5)
    a = x + 1.68 * k
    p.box(a, y, 7.84 * k, 5.36 * k, P, K, 0.8)
    for xx in [a, a + 5.34 * k]:
        p.box(xx, y, 2.5 * k, 5.36 * k, W, K, 0.6)
        for i in range(1, 13):
            p.line(
                xx,
                y + (1 + i * 0.28) * k,
                xx + 2.5 * k,
                y + (1 + i * 0.28) * k,
                M,
                0.22,
            )
        p.line(xx + 1.25 * k, y + k, xx + 1.25 * k, y + 4.36 * k)
        p.line(xx + 0.6 * k, y + 4.7 * k, xx + 0.6 * k, y + 0.6 * k, T, 0.5)
        p.poly(
            [
                (xx + 0.6 * k, y + 0.45 * k),
                (xx + 0.4 * k, y + 0.8 * k),
                (xx + 0.8 * k, y + 0.8 * k),
            ],
            T,
            T,
        )
    p.box(a + 2.82 * k, y + 1.53 * k, 2.2 * k, 2.3 * k, W, K, 0.6)
    p.txt(x + 5.6 * k, y + 2.8 * k, "LIFT", 3.4, K, "middle")
    for dx in (0.84, 10.36):
        p.txt(x + dx * k, y + 2.68 * k, "RISER ?", 3, M, "middle", rot=-90)


def unit(p, x, y, k, n, rear=False):
    # Local distances are measured inward from the private facade.
    sign = -1 if rear else 1

    def Y(d):
        return y + sign * d * k

    def X(d):
        return x + d * k

    def box(a, b, w, h, f=W, col=K, lw=0.35):
        p.box(X(a), min(Y(b), Y(b + h)), w * k, h * k, f, col, lw)

    def label(a, b, s, size=3.7, c=K):
        p.txt(X(a), Y(b) + 1.2, s, size, c, "middle", True)

    def wall(a, b, c, d):
        p.line(X(a), Y(b), X(c), Y(d), K, 0.1 * k)

    w = 4 if n == 1 else 5
    h = 2.4 if n == 3 else 2
    reach = 10.678 if rear else 10.68
    box(0, 0, 11.2, reach, W, K, 0.2 * k)
    box(0, 0, w, h, P, T)
    for i in range(1, int(w * 5)):
        box(i * 0.2, 0, 0.005, h, "none", G, 0.15)
    label(w / 2, h / 2, "BAL   " + str(int(w * h)) + " m²", 3.6, T)
    wall(0, h, w, h)
    wall(w, 0, w, h)
    box(0.5, h - 0.06, 3, 0.12, W, T)
    box(0.4, 7.5, 3, 2.9, S, G)
    box(0.4, 9.75, 3, 0.65, W, M)
    box(0.4, 7.5, 0.6, 2.3, W, M)
    label(2, 8.85, "KITCHEN")
    box(0.8, h + 0.6, 2.9, 0.95, S, M)
    box(1.1, h + 2, 2.3, 0.8, W, M)
    label(2.4, h + 3.3, "LIVING")
    box(4, 4.5, 1.3, 2.1, B, M)
    for i in range(3):
        for a in [3.55, 5.38]:
            box(a, 4.55 + i * 0.69, 0.38, 0.5, S, M)
    for i in range(n):
        a, b = (7.55, 3.63 * i) if i < 2 else (3.92, 0)
        if i == 2:
            a = 5.25
            box(a, 0, 2.30, 3.6, B, R)
            label(6.4, 1.8, "3 ?", 3.6, R)
            continue
        box(a, b, 3.65, 3.62, "#fbf4eb", "none")
        wall(a, b, a, b + 2.65)
        wall(a, b + 3.62, 11.2, b + 3.62)
        box(a + 1.1, b + 0.35, 2.05, 1.65, W, M)
        box(a + 2.65, b + 0.42, 0.41, 1.5, S, M)
        box(11.14, b + 1, 0.12, 1.8, W, T)
        label(a + 1.95, b + 2.85, "BED " + str(i + 1))
    for i in range(1 if n == 1 else 2):
        a = 9.1 - i * 2.15
        box(a, 7.7, 2.05, 2.85, S, K, 0.5)
        box(a + 0.1, 9.4, 1, 1, W, M)
        p.circ(X(a + 1.52), Y(9.8), 0.3 * k, W, M)
        label(a + 1, 8.5, "BATH", 3.2)
        box(a + 0.2, 7.62, 0.85, 0.16, W, "none")
    box(8.1, -0.07, 2.5, 0.14, W, T)
    box(5.05, 10.56, 1.1, 0.24, W, "none")
    wall(5.05, reach, 5.05, reach - 1.1)
    p.parts.append(
        f'<path d="M{X(5.05)} {Y(9.58)} Q{X(6.15)} {Y(9.58)} {X(6.15)} {Y(10.68)}" fill="none" stroke="{M}" stroke-width=".35"/>'
    )
    label(5.55, 8.3, str(n) + "BR", 4.5, T)


def plans(m, rev):
    pages = []
    for i, num, title in [
        (0, "100", "Ground • arrival & parking"),
        (1, "101", "L1–L4 • 1BR + 2BR"),
        (5, "102", "L5–L8 • 2BR + 3BR"),
        (9, "103", "L9 • 2BR + 2BR"),
        (-1, "150", "Roof • coordination zones"),
    ]:
        p = Page(num, title, 100, rev, m.profile)
        pages.append(p)
        x, y = 246, 157
        h = m.depth * 10
        p.north()
        p.txt(
            302,
            82,
            m.profile["street"].upper() + "     /     FRONT",
            5,
            T,
            "middle",
            True,
        )
        p.grid(x, y, 112, h)
        p.dim(x, y - 40, x + 112, y - 40, "11200")
        p.dim(x, y + h + 20, x + 56, y + h + 20, "5600")
        p.dim(x + 56, y + h + 20, x + 112, y + h + 20, "5600")
        p.dim(x - 48, y, x - 48, y + h, "26718")
        for a, b in [(0, 106.8), (106.8, 160.4), (160.4, h)]:
            p.dim(x + 132, y + a, x + 132, y + b, round((b - a) * 100))
        p.box(x, y, 112, h, S, K, 0.7)
        core(p, x, y + 106.8, 10)
        if i > 0:
            ds = m.levels[i]["dwellings"]
            for j, (kind, target) in enumerate(ds):
                unit(p, x, y + j * h, 10, int(kind[0]), bool(j))
                cy = y + 47 + j * 166
                p.line(390, cy, 431, cy, T, 0.35)
                p.txt(
                    438, cy - 4, ["01   /   STREET", "02   /   REAR"][j], 4, T, b=True
                )
                p.txt(438, cy + 9, f"{kind}    /    {target} m² target", 6, b=True)
                p.ref(406, y + 10 + j * (h - 20), "W01", "601", True)
                p.ref(406, y + 99 + j * 69, "D01", "601", True)
            p.note(
                "01   /   Apartment study",
                "Internal areas are brief targets only. Partitions, openings, furniture and balconies test possible zones within the envelope. Net areas and access remain unverified.",
            )
            p.note(
                "02   /   Levels",
                "   /   ".join(
                    l["id"] + "   " + plan_level(l["elevation_m"])
                    for l in m.levels[i : min(i + 4, 10)]
                )
                + " m local. Typical floor-to-floor 3150.",
            )
            p.note(
                "03   /   Coordination",
                "Check side windows for separation. Prove entry, turning, daylight and ventilation before fixing the facade. Door and window tags refer to study types.",
            )
            if i == 5:
                p.note(
                    "04   /   Bedroom conflict",
                    "The third room is only a 2.30 m wide residual zone beside the balcony. The 3BR brief does not fit this arrangement as drawn. Redesign required.",
                    R,
                )
        elif i == 0:
            for j in range(2):
                for a in range(4):
                    Y = y + 2 + j * 161 + a * 26
                    p.box(x + 2, Y, 54, 25, W, G)
                    p.box(x + 7, Y + 3, 44, 19, S, M)
                    p.txt(x + 29, Y + 14, f"P{j * 4 + a + 1:02}", 4, M, "middle")
            p.line(x + 83, y + 65, x + 83, y + 101, R, 0.7, "3 2")
            p.line(x + 67, y + 103, x + 99, y + 103, R, 1.4)
            p.line(x + 99, y + 103, 436, y + 65, R, 0.35)
            p.txt(439, y + 66, "Route blocked by core", 5, R, b=True)
            p.txt(x + 83, y + 55, "ARRIVAL", 4, T, "middle")
            p.txt(x + 83, y + h - 50, "AISLE ?", 4, R, "middle")
            p.note(
                "01   /   Parking stress test",
                "Eight illustrative bay rectangles. The core cuts the aisle and the rear group lacks a proven route. No operable parking count is claimed.",
                R,
            )
            p.note(
                "02   /   Ground +0.000",
                "Resolve pedestrian entry, waste, loading, vehicle crossover, accessible bays and manoeuvring before accepting any yield.",
            )
        else:
            p.box(x + 9, y + 10, 94, 78, P, T)
            p.txt(302, 205, "PLANT RESERVE ?", 4, T, "middle")
            p.txt(302, 372, "DRAINAGE TBC", 4, M, "middle")
            p.note(
                "01   /   Local +31.150",
                "Top of model only. The central outline is the core below. Plant, parapet, lift overrun and roof build-up require additional allowances.",
                R,
            )
            p.note(
                "02   /   Drainage",
                "Falls, overflow, maintenance access and discharge points require consultant design. Reserve area shown for coordination only.",
            )
        p.note(
            "Core   /   42.02 m²",
            "Stair and lift symbols show a spatial test only. No verified fire strategy, landing sizes or accessible circulation. Grid B is the plate centreline.",
        )
        p.note(
            "Sections   /   A-301",
            "S1 runs street to rear. S2 crosses the central core. Arrows are diagrammatic. Refer to A-701 for model quantities.",
        )
        p.line(302, 140, 302, 451, T, 0.22, "7 2 1 2")
        p.line(208, 291, 390, 291, T, 0.22, "7 2 1 2")
        for a, b, t in [(302, 465, "S1"), (401, 291, "S2")]:
            p.ref(a, b, t, "301")
            p.poly(
                [(a + 9, b - 3), (a + 14, b), (a + 9, b + 3)]
                if t == "S1"
                else [(a - 3, b - 9), (a, b - 14), (a + 3, b - 9)],
                T,
                T,
            )
        p.txt(59, 172, "ELEVATION KEY", 4, T, b=True)
        for index, (tag, name, target) in enumerate(
            [
                ("E1", "Street", "201"),
                ("E2", "Rear", "201"),
                ("E3", "East", "202"),
                ("E4", "West", "202"),
            ]
        ):
            yy = 201 + index * 36
            p.ref(69, yy, tag, target)
            p.txt(86, yy + 1.5, name, 4.7, b=True)
        p.line(59, 335, 146, 335, G)
        p.txt(59, 350, "GRID   /   A–C", 4, T, b=True)
        p.txt(59, 365, "2 × 56M grids", 4.6)
        p.txt(59, 377, "1M = 100 mm", 4.6)
        p.txt(
            302,
            506,
            "REAR     /     " + m.profile["rear"].upper() + " SIDE",
            4,
            M,
            "middle",
        )
    return pages

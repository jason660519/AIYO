from aiyo_au_shared.as1100 import TERMS, plan_level

from ..paper import B, G, K, M, P, Page, R, S, T, W
from ..plans import core, plans, site


def facade(p, m, x, base, long, section, flip=False):
    width = (m.depth if long else m.w) * 10
    p.line(x - 8, base, x + width + 8, base, K, 0.8)
    for i, l in enumerate(m.levels):
        h = l["height_m"] * 10
        y = base - l["elevation_m"] * 10 - h
        p.box(x, y, width, h, W if section else S, K, 0.4)
        if section:
            a, w = (106.8, 53.6) if long else (16.8, 78.4)
            p.box(x + a, y, w, h, P, T, 0.5)
            p.box(x + a + w * 0.38, y, w * 0.24, h, S, M)
            for dx in [2, width - 4]:
                p.box(x + dx, y, 2, h, K)
            if i:
                for dx in (
                    [39, 78, width - 78, width - 39] if long else [27, width - 27]
                ):
                    p.line(x + dx, y, x + dx, y + h, M, 0.7)
                if long:
                    for dx in [7, width - 20]:
                        p.box(x + dx, y + h - 8, 13, 6, S, M)
            p.box(x, y, width, 2, K)
        elif i:
            if long:
                spans = [(10, 18), (46.3, 18), (width - 64.3, 18), (width - 28, 18)]
                if flip:
                    spans = []
                elif i < 5:
                    spans = [pair for pair in spans if pair[0] != width - 64.3]
                p.box(x + 106.8, y, 53.6, h, "#c5d5d3", M)
                for z in range(7):
                    p.line(x + 112 + z * 7, y, x + 112 + z * 7, y + h, M, 0.5)
            else:
                n = int(l["dwellings"][int(flip)][0][0])
                spans = [(5, 30), (81, 25)]
                bw = 40 if n == 1 else 50
                bx = x if flip else x + width - bw
                if not flip:
                    spans = [(width - a - w, w) for a, w in spans]
                p.box(bx, y, bw, h, "#c2d7d8", M)
            for a, w in spans:
                p.box(x + a, y + 5, w, 21, "#80acae", K, 0.6)
                p.box(x + a + 1, y + 6, w - 2, 2, M)
                p.line(x + a + w / 2, y + 5, x + a + w / 2, y + 26, W, 0.55)
            if not long:
                for a in range(0, bw, 2):
                    p.line(bx + a, y + h - 11, bx + a, y + h - 2, K, 0.32)
                p.line(bx, y + h - 11, bx + bw, y + h - 11, K, 0.7)
            p.box(x, y + h - 2, width, 2, W, K)
        else:
            p.box(x, y, width, h, "#516d72")
            for j in range(5):
                p.box(x + j * (width - 3) / 4, y, 3, h, S)
        if not long:
            p.line(x + width, y + h, x + width + 9, y + h, M)
            p.txt(
                x + width + 11,
                y + h + 1,
                l["id"] + "  " + plan_level(l["elevation_m"]),
                3.5,
            )
    y = base - m.top * 10
    p.box(x, y, width, 1, K)
    p.dim(x - 13, base, x - 13, y, "31150")
    p.dim(x, base + 14, x + width, base + 14, round(width * 100))
    if section:
        p.line(x - 4, base - 286, x + width + 5, base - 286, R, 0.65, "4 2")
        p.box(x + 4, base - 298, 57, 10, W)
        p.txt(x + 6, base - 291, "+28.600   STUDY TEST", 3.7, R, b=True)
    if section and m.profile.get("preview_top"):
        top = m.profile["preview_top"]
        y2 = base - top * 10
        for dx in [a, a + w]:
            p.line(x + dx, y, x + dx, y2, R, 0.4, "2 1")
        p.line(x + a, y2, x + a + w, y2, R, 0.4, "2 1")
        p.txt(x + width / 2, y2 - 5, f"SCULTA   +{top:.3f}", 3.8, R, "middle", True)
    p.txt(x, y - 4, "ROOF    +31.150", 4, T, b=True)
    if long and not section:
        p.txt(x, base + 32, "STREET" if flip else "REAR", 4, M)
        p.txt(x + width, base + 32, "REAR" if flip else "STREET", 4, M, "end")


def elevations(m, rev):
    pages = []
    for num, title, types in [
        (
            "201",
            "Street & rear elevations",
            [(False, "E1    /    Street"), (False, "E2    /    Rear")],
        ),
        (
            "202",
            "Side elevations",
            [(True, "E3    /    East side"), (True, "E4    /    West side")],
        ),
        (
            "301",
            "Building sections",
            [(True, "S1    /    Longitudinal"), (False, "S2    /    Transverse")],
        ),
    ]:
        section = num == "301"
        p = Page(num, title, 100, rev, m.profile)
        pages.append(p)
        for j, (long, label) in enumerate(types):
            x = ([54, 350] if num == "202" else [66, 432] if section else [105, 389])[j]
            p.txt(x, 86, label, 6.4, T, b=True)
            facade(p, m, x, 451, long, section, j)
        if section:
            p.note(
                "01   /   Height warning",
                "Roof +31.150 is 2.550 m above the +28.600 study test before roof equipment. Confirm planning assumptions and surveyed ground.",
                R,
            )
            p.note(
                "02   /   Reading the cut",
                "Dark poche shows floor and wall allowances. Green marks the shared core. Internal lines indicate zoning only. Vertical service voids need coordination.",
            )
            p.note(
                "03   /   Assembly",
                "Floor depth shown diagrammatically. Steel sections, fire protection, vibration, headroom and structural transfer remain open.",
            )
            if m.profile.get("preview_top"):
                p.note(
                    "Preview discrepancy",
                    f"The dashed core is the auxiliary GLB maximum. It exceeds the study test by {m.profile['preview_top'] - 28.6:.3f} m. Verify the actual lift overrun separately.",
                    R,
                )
            p.ref(350, 238, "D1", "501")
            p.line(333, 238, 341, 238, T)
        else:
            p.note(
                "01   /   Facade test",
                "Indicative opening rhythm and slab edges. Verify facade articulation, finishes and screening against the apartment layouts. No facade system selected.",
            )
            p.note(
                "02   /   Orientation",
                "Street and rear labels follow the study axis. Side labels follow adjoining lots. Confirm all bearings and adjoining openings by survey.",
            )
            p.note(
                "03   /   Open items",
                "Side glazing is conditional on privacy and separation. Blank walls, parking screens and guard design require architectural review.",
                R,
            )
            p.ref(571, 484, "D1", "501")
        p.note(
            "04   /   Vertical stack",
            "Ground 2800 plus nine residential storeys at 3150. Ground is the project zero. No AHD conversion, finished ground profile or parapet is assumed.",
        )
        p.note(
            "05   /   Coordination",
            "Refer to A-101 through A-103 for apartment groups and A-601 for provisional opening types.",
        )
    return pages


def detail(m, rev):
    p = Page("501", "External wall • slab edge", 10, rev, m.profile)
    p.txt(65, 92, "D1    /    Envelope interface study", 7, T, b=True)
    p.txt(110, 151, "OUTSIDE", 5, M)
    p.txt(366, 151, "INSIDE", 5, M)
    x = 233
    p.box(x, 126, 20, 342, B, K, 0.7)
    p.box(x + 3, 126, 3, 342, W, M)
    for i in range(41):
        y = 129 + i * 8
        p.line(x + 7, y, x + 16, y + 4, M)
        p.line(x + 16, y + 4, x + 7, y + 8, M)
    p.box(x + 20, 292, 163, 20, S, K, 0.7)
    for i in range(24):
        a = x + 23 + i * 6.5
        y = 295 + (i % 3) * 5
        p.poly([(a, y), (a + 2, y + 2), (a + 3, y - 1)], G, M, 0.2)
    for a, w, y, h in [(275, 23, 312, 2), (285, 2, 314, 28), (275, 23, 342, 2)]:
        p.box(a, y, w, h, K)
    p.box(x + 20, 312, 8, 21, R)
    p.line(x + 20, 289, 416, 289, K, 0.6)
    p.dim(x, 112, x + 20, 112, "200*")
    for i, (a, y, z, label) in enumerate(
        [
            (234, 175, 164, "Outer skin"),
            (237, 210, 214, "Drained cavity"),
            (246, 250, 260, "Insulation zone"),
            (256, 324, 373, "Edge seal review"),
        ]
    ):
        p.line(a, y, 199, z, T)
        p.line(199, z, 122, z, T)
        p.txt(122, z - 3, label, 4.4, b=True)
    for y, a, label in [
        (289, 416, "FFL   /   local"),
        (306, 416, "Floor zone"),
        (343, 298, "Steel support study"),
    ]:
        p.line(a, y, 460, y, T)
        p.txt(465, y + 1, label, 4.5, b=True)
    p.note(
        "D1   /   Scope",
        "Illustrative junction only. The 200 mm dimension is the overall external wall deduction used for the area screen. Internal layer splits are diagrammatic.",
    )
    p.note(
        "Design hold",
        "Do not size or procure from this study. Verify load path, fire stopping, cavity drainage, movement, weatherproofing and thermal continuity with consultants.",
        R,
    )
    p.note(
        "Material key",
        "Dark section = steel concept. Aggregate marks = floor zone. Zigzag = insulation. Rust = unresolved interface. Project symbols pending full Table 5.1 review.",
    )
    p.ref(551, 470, "S1", "301")
    return p


def schedule(m, rev):
    p = Page("601", "Opening types & core", 50, rev, m.profile)
    p.txt(49, 90, "01    /    Core test at 1:50", 6, T, b=True)
    core(p, 70, 159, 20)
    p.dim(70, 137, 294, 137, "11200")
    p.dim(103.6, 283, 260.4, 283, "7840")
    p.dim(316, 159, 316, 266.2, "5360")
    for i, (code, name, w) in enumerate(
        [
            ("D01", "Unit entry", 1100),
            ("D02", "Balcony slider", 3000),
            ("W01", "End window", 2500),
            ("W02", "Side window", 1800),
        ]
    ):
        x = 56 + i * 141
        p.txt(x, 368, code, 7, T, b=True)
        p.txt(x, 382, name, 4.7, b=True)
        p.box(x, 403, w / 50, 42, P if i else B, K, 0.6)
        p.line(x, 445, x + w / 100, 403, M)
        p.line(x + w / 100, 403, x + w / 50, 445, M)
        if i:
            p.line(x + w / 100, 403, x + w / 100, 445, K, 0.5)
        p.dim(x, 459, x + w / 50, 459, w)
    p.txt(370, 166, "Core footprint", 6, T, b=True)
    for j, t in enumerate(
        [
            "42.02 m²   /   allocation only",
            "Two stair symbols and a lift reserve",
            "Landings, door swings and lobbies unresolved",
            "No exit strategy or shaft sizes confirmed",
        ]
    ):
        p.txt(370, 187 + 12 * j, t, 4.7)
    p.note(
        "01   /   Type schedule",
        "Study widths in mm. Elevation heights and linework are symbolic. All openings require an instance schedule, handing, clearances, glazing and performance criteria.",
    )
    p.note(
        "02   /   Coordination",
        "D01 links the shared zone to each unit. D02 serves the inset balcony. W01 faces the street or rear. W02 is a provisional side opening.",
    )
    p.note(
        "03   /   Fire and access",
        "The stair figures are symbols. Riser count, egress, lobby depth, refuge, accessible turning and lift selection require specialist review.",
        R,
    )
    return p


def area(m, rev):
    p = Page("701", "Area & height reconciliation", None, rev, m.profile)
    p.txt(45, 86, "01    /    Floor schedule", 7, T, b=True)
    for i, l in enumerate([None] + m.levels):
        y = 117 + 20 * i
        p.box(43, y - 12, 560, 20, K if not i else S if i % 2 else W)
        vals = (
            ["Level", "Local m", "Rise m", "Mix", "Target m²", "Plate m²", "Screen m²"]
            if not i
            else [
                l["id"],
                plan_level(l["elevation_m"]),
                f"{l['height_m']:.3f}",
                " + ".join(d[0] for d in l["dwellings"]) or "Parking",
                sum(d[1] for d in l["dwellings"]) or "—",
                f"{m.plate:.3f}",
                f"{m.screen:.3f}" if i > 1 else "0.000",
            ]
        )
        for x, v in zip([51, 110, 181, 254, 350, 440, 526], vals):
            p.txt(x, y, v, 4.7, W if not i else K, b=i == 0)
    p.line(43, 331, 603, 331, K, 0.5)
    for x, v in zip(
        [51, 254, 350, 440, 526],
        ["Total", "18 homes", "1350", f"{m.plate * 10:.3f}", f"{m.gfa:.3f}"],
    ):
        p.txt(x, 345, v, 5.2, T, b=True)
    for i, (label, actual, test, unit) in enumerate(
        [("Area", m.gfa, m.area * 2.86, "m²"), ("Height", m.top, 28.6, "m")]
    ):
        y = 406 + i * 60
        p.txt(45, y, label, 6, b=True)
        w = 337 * test / actual
        p.box(123, y - 9, w, 11, T)
        p.box(123 + w, y - 9, 337 - w, 11, R)
        p.txt(123, y + 13, f"Test   {test:,.3f} {unit}", 4.6)
        p.txt(474, y, f"+{actual - test:,.3f} {unit}", 6, R, b=True)
    p.note(
        "01   /   Study method",
        "Each residential plate uses (11.20 − 0.40) × (26.718 − 0.40) less 7.84 × 5.36 for the core. Ground is excluded. No balcony deduction. Totals use unrounded inputs.",
    )
    p.note(
        "02   /   Reconciliation",
        f"Area screen {m.gfa:,.3f} m² divided by {m.area} m² gives {m.fsr:.4f}:1. Confirm every exclusion. Unit targets are separate from the area screen.",
    )
    p.note(
        "03   /   Test exceeded",
        "The R01 inner +30% sensitivity uses 2.86:1 and 28.60 m. The original 31.20 m input is superseded for this comparison. Eligibility and controls are unverified.",
        R,
    )
    p.note(
        "04   /   Decision",
        "Re-test the envelope and core before developing this scheme. Survey, roof overrun, parking and the affordable component remain unresolved.",
    )
    return p


def cover(m, rev, pages):
    p = Page("000", "Drawing register", None, rev, m.profile)
    p.txt(42, 104, m.profile["street"], 27, b=True)
    p.txt(44, 127, "G + 9     /     A P A R T M E N T     S T U D Y", 6, T, b=True)

    def pt(x, y, z):
        return (220 + 9 * x - 6 * y, 401 + 3.7 * x + 2.5 * y - 8.3 * z)

    def face(coords, c):
        p.poly([pt(*v) for v in coords], c, K, 0.28)

    w, d = m.w, m.depth
    face([(-2, -2, 0), (w + 2, -2, 0), (w + 2, d + 2, 0), (-2, d + 2, 0)], S)
    for i, l in enumerate(m.levels):
        z = l["elevation_m"]
        t = z + l["height_m"]
        face([(0, d, z), (w, d, z), (w, d, t), (0, d, t)], "#b5d4cf" if i else M)
        face([(w, 0, z), (w, d, z), (w, d, t), (w, 0, t)], "#ecf1ea" if i else M)
        if i:
            for a in [1, 4.63, d - 6.43, d - 2.8]:
                face(
                    [
                        (w, a, z + 0.45),
                        (w, a + 1.8, z + 0.45),
                        (w, a + 1.8, t - 0.45),
                        (w, a, t - 0.45),
                    ],
                    T,
                )
            for a in [1, 3.5, 8]:
                face(
                    [
                        (a, d, z + 0.28),
                        (a + 2, d, z + 0.28),
                        (a + 2, d, t - 0.4),
                        (a, d, t - 0.4),
                    ],
                    M,
                )
            for a in range(21):
                p.line(*pt(0.25 * a, d, z + 0.2), *pt(0.25 * a, d, z + 1.1), K, 0.27)
            p.line(*pt(0, d, z + 1.1), *pt(5, d, z + 1.1), K, 0.42)
        face([(w, 0, t - 0.22), (w, d, t - 0.22), (w, d, t), (w, 0, t)], W)
        face([(0, d, t - 0.22), (w, d, t - 0.22), (w, d, t), (0, d, t)], W)
    face([(0, 0, m.top), (w, 0, m.top), (w, d, m.top), (0, d, m.top)], P)
    p.txt(361, 100, "SHEET INDEX    /    SELECT TO OPEN", 5.4, T, b=True)
    for j, q in enumerate([p] + pages):
        y = 132 + 24 * j
        p.line(361, y - 15, 610, y - 15, G)
        p.txt(361, y, q.view.sheet, 5.2, T, b=True)
        p.txt(400, y, q.view.title, 4.9, b=True)
        p.txt(610, y, "1:" + str(q.view.scale) if q.view.scale else "NTS", 4, M, "end")
        p.links.append((360, y - 14, 252, 21, q.view.sheet))
    p.note(
        "01   /   Brief",
        m.profile["address"]
        + ", "
        + m.profile["locality"]
        + ". Ground parking with nine residential floors. A2 mix: four one-bedroom, ten two-bedroom and four three-bedroom apartments.",
    )
    p.note(
        "02   /   Decision required",
        "The G+9 test exceeds the case height and area scenarios. Review A-701 first. The owner has not frozen this design.",
        R,
    )
    p.note(
        "03   /   Evidence",
        "APT_9S parameters R01 and APT_G9 area study R01. Apartment brief and historical context inform the diagrams. The axonometric is illustrative.",
    )
    p.note(
        "04   /   Issue status",
        "Internal concept only. No survey, statutory determination, certified dimensions or construction details. Do not scale for site work.",
    )
    return p


def legend(m, rev):
    p = Page("001", "Conventions & key", None, rev, m.profile)
    p.txt(54, 93, "01    /    Reference vocabulary", 7, T, b=True)
    for i, (k, (name, _)) in enumerate(TERMS.items()):
        y = 130 + i * 27
        p.line(54, y - 12, 276, y - 12, G)
        p.txt(54, y, k, 5, T, b=True)
        p.txt(99, y, name, 5)
    p.txt(333, 93, "02    /    Sheet notation", 7, T, b=True)
    for i, (tag, num, label) in enumerate(
        [
            ("E1", "201", "Elevation"),
            ("S1", "301", "Building section"),
            ("D1", "501", "Detail"),
            ("W01", "601", "Window type"),
            ("D01", "601", "Door type"),
        ]
    ):
        y = 130 + i * 35
        p.ref(348, y, tag, num, i > 2)
        p.txt(380, y + 2, label + "    /    A-" + num, 5)
    for i, (col, label) in enumerate(
        [
            (K, "Cut line"),
            (M, "Visible profile"),
            (T, "Reference or shared zone"),
            (R, "Conflict or historical removal"),
        ]
    ):
        y = 337 + i * 32
        p.line(333, y, 369, y, col, [0.7, 0.35, 0.25, 0.55][i])
        p.txt(380, y + 2, label, 4.8)
    p.note(
        "01   /   Drawing basis",
        "AS 1100.301—2008 with Amendment 1, selected conventions. Verify against AS 1100.101 and project requirements. This set is not a compliance certificate.",
    )
    p.note(
        "02   /   Reading levels",
        "Positive metres from local ground. RL and FFL require a confirmed datum. Spot levels, terrain and gradients await survey.",
    )
    p.note(
        "03   /   Module",
        "1M = 100 mm. Horizontal reference bays are 56M. The 26718 work depth stays unrounded. Numbered rows locate core faces and the envelope.",
    )
    p.note(
        "04   /   References",
        "Upper segment identifies the view. Lower digits identify the A-series sheet. Square references give opening class and type. Use the index link to return.",
    )
    p.note(
        "05   /   Project terms",
        "GFA = gross floor area. FSR = floor space ratio. NTS = not to scale. BR = bedroom. BAL = balcony. TBC = to be confirmed. DA = development application.",
    )
    return p


def build(m, rev):
    m.check_template()
    pages = [
        legend(m, rev),
        site(m, rev),
        *plans(m, rev),
        *elevations(m, rev),
        apartments(m, rev),
        detail(m, rev),
        schedule(m, rev),
        area(m, rev),
    ]
    return [cover(m, rev, pages)] + pages


def apartments(m, rev):
    from ..plans import unit

    p = Page("401", "Apartment studies • enlarged", 50, rev, m.profile)
    p.north(597, 96)
    for j, n in enumerate([2, 3]):
        x = 62 + j * 296
        rear = j == 1
        p.txt(
            x,
            110,
            ["01   /   L5–8 street unit", "02   /   L5–8 rear unit"][j],
            6,
            T,
            b=True,
        )
        unit(p, x, 372.6 if rear else 159, 20, n, rear)
        p.dim(x, 139, x + 224, 139, "11200")
        p.dim(x - 13, 159, x - 13, 372.6, "10678*" if rear else "10680")
        for a, b in [(0, 100), (100, 151), (151, 224)]:
            p.dim(x + a, 394, x + b, 394, (b - a) * 50)
        p.txt(
            x,
            424,
            ["2BR    /    75 m² target", "3BR    /    95 m² target"][j],
            6,
            b=True,
        )
        p.txt(
            x,
            440,
            ["Street balcony   5000 × 2000", "Rear balcony   5000 × 2400"][j],
            5,
            M,
        )
        p.ref(x + 203, 440, "01", "102")
    p.note(
        "01   /   Reading the plan",
        "Both units use the full plate width for a first fit test. Street at top. Shared circulation is omitted here. See A-102 for core position.",
    )
    p.note(
        "02   /   Depth",
        "* Front reach 10680. Rear reach is 10678 to the inside grid line. Dimensions show gross zones. Verify all usable room areas independently.",
    )
    p.note(
        "03   /   Failed room test",
        "The shaded residual strip at the rear measures 2300 × 3600 before partitions. The brief tests 3000 × 3330 for a secondary bedroom. The layout needs a new distribution.",
        R,
    )
    p.note(
        "04   /   Next iteration",
        "Test moving the balcony and reducing apartment count before committing to this mix. Check entry doors, wardrobes, laundry, clearances and windows.",
    )
    return p

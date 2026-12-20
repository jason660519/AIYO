"""Six A3 concept sheets for an option with a ground-level EV court and no basement.

Everything drawn comes from the option's design_parameters.json. Wording that belongs to one case
(`drawing_notes`, `height_lines`) lives there too. The 79-sheet register stays with the G+9 scheme.

    aiyo-draw option-sheets --study <study> --option STH_G8_NB --revision R02
"""

import json
import math
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

from aiyo_all_countries_shared.drawing import DrawingError

from .ground_parking import B85, plan_manoeuvre
from .naming import drawing_stem, option_label, sheet_filename
from .options import DRAWINGS, PREFIX, REGISTER, option_context, option_court, read_option

INK, MUTED, WARN, TEAL = "#142f39", "#526d74", "#b44926", "#0f766e"
ROOM = {"retail": "#f3dcb8", "lobby": "#cfe6e0", "core": "#c3ccd2", "services": "#dcd6c6"}


class Page:
    """Plan frame: street at the bottom and the x-max neighbour on the right, as on the G+9 sheets."""

    def __init__(self, head: dict, sheet_id: str, title: str, category: str, scale: int | None, ox=0.0, oy=0.0):
        self.sheet_id, self.title, self.category, self.scale = sheet_id, title, category, scale
        self.k, self.ox, self.oy = (1000 / scale if scale else 1), ox, oy
        self.parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297" font-family="Arial, sans-serif">',
            '<rect width="420" height="297" fill="#fff"/>',
            f'<rect x="8" y="8" width="404" height="281" fill="none" stroke="{INK}" stroke-width=".5"/>',
            f'<path d="M8 27H412M8 274H412" stroke="{INK}" stroke-width=".3"/>',
        ]
        self.text(14, 16, head["label"], 4.2, TEAL, bold=True)
        self.text(14, 23.5, title, 5, bold=True)
        self.text(406, 16, "CONCEPT REVIEW", 3.8, WARN, "end", True)
        self.text(406, 23.5, "NOT FOR DA OR CONSTRUCTION", 3.2, WARN, "end", True)
        self.text(14, 283, f"{head['lot']} · {f'1:{scale} @ A3' if scale else 'NTS'} · Survey and sign-off pending", 3.2, MUTED)
        self.text(406, 284, f"{head['code']}   {sheet_id}   {head['rev']}", 6, INK, "end", True)

    def text(self, x, y, value, size=3.2, colour=INK, anchor="start", bold=False):
        self.parts.append(
            f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{colour}" text-anchor="{anchor}" '
            f'font-weight="{700 if bold else 400}">{escape(str(value))}</text>'
        )

    def at(self, x, y):
        return self.ox + x * self.k, self.oy - y * self.k

    def rect(self, x, y, w, h, fill="none", stroke=INK, width=0.35, dash="", opacity=1):
        a, b = self.at(x, y + h)
        self.parts.append(
            f'<rect x="{a:.2f}" y="{b:.2f}" width="{w * self.k:.2f}" height="{h * self.k:.2f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}" stroke-dasharray="{dash}" fill-opacity="{opacity}"/>'
        )

    def box(self, r, fill, stroke=INK, width=0.35):
        self.rect(r["x"], r["y"], r["w"], r["d"], fill, stroke, width)

    def poly(self, points, fill="none", stroke=INK, width=0.5, opacity=1):
        path = " ".join("{:.2f},{:.2f}".format(*self.at(*p)) for p in points)
        self.parts.append(f'<polygon points="{path}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" fill-opacity="{opacity}"/>')

    def label(self, x, y, value, size=3, colour=INK, anchor="middle", bold=False):
        self.text(*self.at(x, y), value, size, colour, anchor, bold)

    def dim(self, x0, y0, x1, y1):
        (a, b), (c, e) = self.at(x0, y0), self.at(x1, y1)
        upright = abs(x0 - x1) < 1e-6
        self.parts.append(f'<line x1="{a:.2f}" y1="{b:.2f}" x2="{c:.2f}" y2="{e:.2f}" stroke="{WARN}" stroke-width=".25"/>')
        self.text((a + c) / 2 + (2.2 if upright else 0), (b + e) / 2 - (0 if upright else 1),
                  f"{math.hypot(x1 - x0, y1 - y0):.2f}", 2.8, WARN, "start" if upright else "middle")

    def notes(self, x, y, lines):
        for i, line in enumerate(lines):
            self.text(x, y + i * 5.6, line, 3.4)

    def table(self, x, y, rows, widths):
        for i, row in enumerate(rows):
            left = x
            for cell, w in zip(row, widths):
                self.text(left, y + i * 8, cell, 3.6, bold=i == 0)
                left += w
            self.parts.append(f'<line x1="{x}" y1="{y + i * 8 + 2.6}" x2="{left}" y2="{y + i * 8 + 2.6}" stroke="#b9c6cb" stroke-width=".25"/>')

    def svg(self) -> str:
        return "".join(self.parts) + "</svg>"


def _middle(r):
    return r["x"] + r["w"] / 2, r["y"] + r["d"] / 2


def _site(page, m, court, cars=True):
    profile = m.profile
    xs, ys = [x for x, _ in m.vertices], [y for _, y in m.vertices]
    page.poly(m.vertices, "#eef3ea")
    page.label(max(xs) * 0.62, -3.4, str(profile.get("street", "Street")).upper(), 3.4, bold=True)
    page.label(min(xs) - 3.2, max(ys) / 2, f"No. {profile.get('east', '')}")
    page.label(max(xs) + 3.6, max(ys) / 2, f"No. {profile.get('west', '')}")
    for r in (court["lane"], court["aisle"]):
        page.box(r, "#d5dde1", "#8fa0a8", 0.2)
    if court["shared_zone"]:
        page.box(court["shared_zone"], "#f6e3a1", "#8fa0a8", 0.2)
    for b in court["bays"]:
        page.box(b, "#bcd6ee" if b["accessible"] else "#fff")
        if cars:
            w, d = court["vehicle"]["w"], court["vehicle"]["d"]
            page.rect(b["cx"] - w / 2, b["cy"] - d / 2, w, d, "none", "#5b7c8d", 0.25, "1 .6")
        page.label(b["cx"], b["cy"], b["id"], bold=True)
    for r in court["rooms"]:
        page.box(r, ROOM.get(r["use"], "#eee"), width=0.6)
        if r["w"] > 5:
            x, y = _middle(r)
            page.label(x, y, r["label"], 3, bold=True)
            page.label(x, y - 1.3, f"{r['w'] * r['d']:.1f} m² gross", 2.8)
    for c in court["columns"]:
        page.box(c, INK)


def _ground(page, m, court, d):
    _site(page, m, court)
    page.rect(m.x, m.y, m.w, m.depth, "none", TEAL, 0.4, "3 1.5")
    lane, aisle, bay = court["lane"], court["aisle"], court["bays"][0]
    page.label(*_middle(aisle), "Aisle")
    page.label(lane["x"] + lane["w"] / 2, bay["y"] / 2, "Lane", 2.6)
    page.dim(lane["x"], 2, lane["x"] + lane["w"], 2)
    edge = max(x for x, _ in m.vertices) + 0.5
    for r in (bay, aisle):
        page.dim(edge, r["y"], edge, r["y"] + r["d"])
    small = [f"{r['label']}: {r['w'] * r['d']:.1f} m² gross" for r in court["rooms"] if r["w"] <= 5]
    page.notes(190, 50, [
        "No basement. Dashed green line: upper floors above.",
        f"{len(court['bays'])} EV bays, {bay['w']} × {bay['d']} m.",
        *small,
        *d.get("drawing_notes", {}).get("A-100", []),
    ])


def _typical(page, m, court, d):
    cx, cy, cw, cd = m.x + m.core[0], m.y + m.core[1], m.core[2], m.core[3]
    page.rect(m.x, m.y, m.w, m.depth, "#fff", width=0.9)
    page.rect(m.x, m.y, m.w, cy - m.y, "#e8f0fa")
    page.rect(m.x, cy + cd, m.w, m.y + m.depth - cy - cd, "#eaf5ea")
    page.rect(cx, cy, cw, cd, "#c3ccd2", width=0.7)
    mid = m.x + m.w / 2
    homes = m.res_levels[0]["dwellings"]
    for (kind, area), y in zip(homes, ((m.y + cy) / 2, (cy + cd + m.y + m.depth) / 2)):
        page.label(mid, y, f"{kind} · {area} m² target", 4.5, bold=True)
    page.label(mid, cy + cd / 2, f"Lift and stairs · {m.core_area_m2:.0f} m²", 3.4)
    page.dim(m.x, m.y - 2, m.x + m.w, m.y - 2)
    page.dim(m.x + m.w + 0.6, m.y, m.x + m.w + 0.6, m.y + m.depth)
    q = d["metrics"]
    page.notes(200, 60, [
        f"Plate {q['plate_m2']} m², GFA proxy {q['gfa_per_res_level_m2']} m² per level.",
        f"{m.unit_count} homes: " + ", ".join(f"{n} × {k}" for k, n in sorted(m.mix.items())) + ".",
        "Zones only. Rooms, risers, balconies and storage not designed.",
        *d.get("drawing_notes", {}).get("A-101", []),
    ])


def _manoeuvres(page, m, court, d, found):
    _site(page, m, court, cars=False)
    ids = [b["id"] for b in court["bays"]]
    f, b, h = B85["length"] - B85["rear_overhang"], -B85["rear_overhang"], B85["width"] / 2
    for bay, colour in ((ids[0], TEAL), (ids[-1], WARN)):
        for x, y, a in (found[bay]["in"] or {"poses": []})["poses"][::3]:
            page.poly([(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
                       for u, v in ((f, h), (f, -h), (b, -h), (b, h))], colour, colour, 0.12, 0.06)
    count = lambda r: r["gear_changes"] if r else "no route found"
    page.notes(190, 50, [
        "Gear changes for an ordinary B85 car (screening search):",
        *[f"{i}:  in {count(r['in'])},  out {count(r['out'])}" for i, r in found.items()],
        "",
        f"Shown: entry to {ids[0]} (green) and {ids[-1]} (orange).",
        "HOLD: traffic engineer to certify to AS 2890.1.",
    ])


def _elevation(page, m, court, d):
    rooms = court["rooms"]
    left, right = min(r["x"] for r in rooms), max(r["x"] + r["w"] for r in rooms)
    for lv in m.levels:
        ground = lv["id"] == "G"
        page.rect(left if ground else m.x, lv["elevation_m"], right - left if ground else m.w, lv["height_m"], "#f3dcb8" if ground else "#e8f0fa")
        page.label(m.x - 1.2, lv["elevation_m"] + 0.3, f"{lv['id']} +{lv['elevation_m']:.2f}", 2.8, anchor="end")
    over = d["metrics"]["lift_overrun_m"]
    page.rect(m.x + m.core[0], m.top, m.core[2], over - m.top, "#c3ccd2")
    for i, (z, name) in enumerate(d.get("height_lines", [[d["height_control_m"], "Height control"]])):
        (a, y), (c, _) = page.at(-4, z), page.at(m.x + m.w + 14, z)
        colour = ("#7a4fb5", TEAL, WARN)[i % 3]
        page.parts.append(f'<line x1="{a}" y1="{y}" x2="{c}" y2="{y}" stroke="{colour}" stroke-width=".4" stroke-dasharray="3 1.5"/>')
        page.text(c + 1, y + 1, name, 3, colour)
    page.notes(240, 60, [
        f"Roof +{m.top:.2f} m, lift overrun +{over:.2f} m.",
        f"Top floor level +{m.levels[-1]['elevation_m']:.2f} m.",
        "Heights are relative to the ground slab, not AHD.",
    ])


def _section(page, m, court, d):
    for lv in m.levels[1:]:
        page.rect(m.y, lv["elevation_m"], m.depth, lv["height_m"], "#e8f0fa")
        page.label(m.y - 1, lv["elevation_m"] + 0.4, f"{lv['id']} +{lv['elevation_m']:.1f}", 2.6, anchor="end")
    height = m.levels[0]["height_m"]
    shop = next(r for r in court["rooms"] if r["use"] == "retail")
    page.rect(shop["y"], 0, shop["d"], height, "#f3dcb8")
    page.rect(m.y + m.core[1], 0, m.core[3], d["metrics"]["lift_overrun_m"], "#c3ccd2", opacity=0.8)
    for r, name, colour in ((court["bays"][0], "EV", "#bcd6ee"), (court["aisle"], "Aisle", "#d5dde1")):
        page.rect(r["y"], 0, r["d"], 0.15, colour)
        page.label(r["y"] + r["d"] / 2, 1.2, name)
    page.label(shop["y"] + shop["d"] / 2, height / 2, "Retail")
    depth = min(y for _, y in m.vertices if y > m.y)
    page.rect(0, -0.2, depth, 0.2, "#8fa0a8")
    page.label(0, -2.4, str(m.profile.get("street", "Street")))
    page.label(depth, -2.4, "Rear")
    page.label(depth / 2, -5, "No basement", 3.4, WARN, bold=True)


def _schedule(page, m, court, d):
    q = d["metrics"]
    rows = [["Level", "Use", "Gross m²", "GFA proxy m²", "Homes"],
            ["G", "Retail, lobby, services", q["ground_enclosed_gross_m2"], q["gfa_ground_m2"], 0]]
    rows += [[lv["id"], " + ".join(f"{k} {a}" + (" affordable" if k in lv.get("affordable", []) else "") for k, a in lv["dwellings"]),
              q["plate_m2"], q["gfa_per_res_level_m2"], len(lv["dwellings"])] for lv in m.res_levels]
    rows.append(["Total", "", round(q["residential_gross_m2"] + q["ground_enclosed_gross_m2"], 2), q["gfa_total_m2"], m.unit_count])
    page.table(20, 42, rows, [40, 110, 60, 60, 30])
    y = 42 + 8 * len(rows) + 6
    page.text(20, y, f"FSR {q['fsr']} against a conditional limit of {d['target_fsr']}; headroom {q['gfa_headroom_m2']} m² GFA.", 4)
    demand = d["parking_demand"]
    have = demand["provided"]
    table = [["Parking rate", "Residents", "Visitors", "Retail", "Service", "Required", "Provided", "Shortfall"]]
    for key, v in demand.items():
        if key != "provided":
            table.append([key.replace("_", " "), v["residents"], round(v["visitors"], 1), round(v["retail"], 1), v.get("service", 0), v["total"], have, v["total"] - have])
    page.table(20, y + 16, table, [110, 35, 30, 30, 30, 35, 35, 30])


SHEETS = (
    ("A-100", "Ground Floor and Site Plan", "Plans & Parking", 200, 60, 235, _ground),
    ("A-101", "Typical Upper Floor Plan", "Plans & Parking", 125, 50, 290, _typical),
    ("A-152", "EV Manoeuvres for an Ordinary Car", "Plans & Parking", 200, 60, 235, _manoeuvres),
    ("A-201", "Street Elevation", "Elevations", 150, 60, 250, _elevation),
    ("A-301", "Long Section", "Sections", 200, 60, 225, _section),
    ("A-701", "Area and Parking Schedule", "Compliance & Solar", None, 0, 0, _schedule),
)


def build_option_sheets(model, option: dict, rev: str, found: dict | None = None) -> tuple[list[Page], dict]:
    """Draw every sheet. `found` carries manoeuvre results so tests need not search again."""
    d, court = model.source["design"], option_court(model)
    if found is None:
        found = {b["id"]: {way: plan_manoeuvre(court, b["id"], way == "out") for way in ("in", "out")} for b in court["bays"]}
    head = {"label": option_label(model.profile, option["code"], option["title"]), "code": option["code"],
            "lot": model.profile.get("lot", ""), "rev": rev}
    pages = []
    for sheet_id, title, category, scale, ox, oy, draw in SHEETS:
        page = Page(head, sheet_id, title, category, scale, ox, oy)
        draw(page, model, court, d, *([found] if draw is _manoeuvres else []))
        pages.append(page)
    return pages, found


def write_option_sheets(study: Path, option_id: str, rev: str, renderer=None) -> Path:
    """Write SVGs, the register the web catalogue reads, the manoeuvre check and, with a renderer, one PDF."""
    path, option = read_option(study, PREFIX + option_id)
    if "code" not in option:
        raise DrawingError(f"{option_id}: add a `code` such as STH-G8-NB to option.json")
    out = path.parent / DRAWINGS / rev
    if (out / REGISTER).exists():
        raise DrawingError(f"{rev} exists. Select a new revision.")
    ctx = option_context(study, PREFIX + option_id, rev)
    pages, found = build_option_sheets(ctx.model, option, rev)
    profile, code = ctx.model.profile, option["code"]
    (out / "SVG").mkdir(parents=True, exist_ok=True)
    files, rows = [], []
    for p in pages:
        files.append(out / "SVG" / sheet_filename(profile, code, p.sheet_id, p.title, rev))
        files[-1].write_text(p.svg(), encoding="utf-8")
        rows.append({"sheet_id": p.sheet_id, "title_en": p.title, "category": p.category, "scale": p.scale, "file": f"SVG/{files[-1].name}"})
    check = {"method": "Hybrid A* search, kinematic B85 car. Screening only, not a certified swept path.", "vehicle": B85,
             "gear_changes": {i: {w: r and r["gear_changes"] for w, r in ways.items()} for i, ways in found.items()}}
    (out / (drawing_stem(profile, code, "A-152", "EV Manoeuvre Check", rev) + ".json")).write_text(json.dumps(check, indent=1), encoding="utf-8")
    if renderer:
        with TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "set.pdf"
            renderer.render(files, pdf)
            (out / (drawing_stem(profile, code, "Concept Drawings", rev) + ".pdf")).write_bytes(pdf.read_bytes())
    # Last, so the catalogue never lists a half-written set.
    (out / REGISTER).write_text(json.dumps({"schema": "aiyo.option_sheet_register", "version": "1.0.0", "option_code": code,
                                            "label": option_label(profile, code, option["title"]), "revision": rev, "paper": "A3 landscape (420 × 297 mm)", "sheets": rows},
                                           indent=1, ensure_ascii=False), encoding="utf-8")
    return out

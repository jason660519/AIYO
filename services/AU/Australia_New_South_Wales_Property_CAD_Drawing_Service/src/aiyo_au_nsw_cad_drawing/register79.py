"""79-sheet A1 architectural drawing register and SVG sheet primitives (AS 1100.301)."""

from __future__ import annotations

import base64
import re
from html import escape
from pathlib import Path
from textwrap import wrap

from aiyo_all_countries_shared.drawing import Viewport
from aiyo_au_shared.as1100 import LINES

from .case_text import fill, fill_for, tokens
from .naming import short_address

# Palette (matches AIYO house style + Blender R02 facade)
K = "#142f39"  # primary dark ink
M = "#526d74"  # secondary muted ink
T = "#00776f"  # accent teal
P = "#d8ede6"  # pale teal fill
S = "#eef3f2"  # soft grey-teal fill
G = "#afc1c2"  # grid / light stroke
R = "#b44926"  # alert / hold / setback terracotta
B = "#f6e7d9"  # warm highlight fill
W = "#ffffff"
BRICK = "#9e5c3e"
DARK_BRICK = "#593b2e"
WARM_WHITE = "#eceae3"
BRONZE = "#8a6236"
GLASS = "#c6dae2"
SLAB = "#d3d9dc"
DEEP_SOIL = "#cce5c8"
SHADOW = "#9aaab2"

# 79-sheet register in 11 categories. Titles carry case tokens (see case_text).
SHEET_MANIFEST: list[tuple[str, str, str, int | None]] = [
    ("A-000", "01 Document & Index", "Cover Sheet & 79-Sheet Drawing Register", None),
    ("A-001", "01 Document & Index", "General Notes, AS 1100 Symbols & Material Key", None),
    ("A-010", "02 Site & Existing Conditions", "Location Plan & Walking Network", 1000),
    ("A-011", "02 Site & Existing Conditions", "Existing Survey & Datum Reference (Provisional)", 200),
    ("A-012", "02 Site & Existing Conditions", "Context Massing, Neighbour Windows & Streetscape", 500),
    ("A-013", "02 Site & Existing Conditions", "Site Analysis — Sun, Wind & Environmental Constraints", 500),
    ("A-014", "02 Site & Existing Conditions", "Existing Retention, Demolition & Historical Footprint", 200),
    ("A-015", "02 Site & Existing Conditions", "Tree Inventory, Protection Zones & Canopy Strategy", 200),
    ("A-040", "02 Site & Existing Conditions", "Proposed Site Plan & Setbacks", 200),
    ("A-100", "03 Floor Plans & Parking", "Ground Floor Plan — Arrival, Lobby & Car Lift Portal", 100),
    ("A-101", "03 Floor Plans & Parking", "Typical Floor Plan L1–L4 — 1BR + 2BR", 100),
    ("A-102", "03 Floor Plans & Parking", "Typical Floor Plan L5–L8 — 2BR + 3BR Revised (L8 -1.45 m)", 100),
    ("A-103", "03 Floor Plans & Parking", "Level 9 Penthouse Plate — 2BR + 2BR Revised (-2.60 m)", 100),
    ("A-150", "03 Floor Plans & Parking", "Roof Plan — Drainage, Parapet & Overrun", 100),
    ("A-151", "03 Floor Plans & Parking", "B1 Mechanical EV Parking — 18-Bay vs 15-Bay Tolerance Study", 100),
    ("A-152", "03 Floor Plans & Parking", "Vehicle Access, Car Lift & Lateral Transfer Paths", 100),
    ("A-153", "03 Floor Plans & Parking", "Street-to-Lobby Accessible Path of Travel", 100),
    ("A-154", "03 Floor Plans & Parking", "Waste Storage & Collection Route", 100),
    ("A-155", "03 Floor Plans & Parking", "Bicycle Parking, Resident Storage & Services", 100),
    ("A-156", "03 Floor Plans & Parking", "Roof Plant Screen, Solar PV & Maintenance Access", 100),
    ("A-201", "04 Elevations & Streetscape", "North Elevation — {street} Street Frontage", 100),
    ("A-202", "04 Elevations & Streetscape", "South Elevation — Rear Yard / {rear}", 100),
    ("A-203", "04 Elevations & Streetscape", "East Elevation — Facing {east_no} {street}", 100),
    ("A-204", "04 Elevations & Streetscape", "West Elevation — Facing {west_no} {street}", 100),
    ("A-205", "04 Elevations & Streetscape", "Continuous Streetscape — {east_no} / {site_no} / {west_no} {street}", 200),
    ("A-206", "04 Elevations & Streetscape", "Oblique Street Sightlines & Stepped Roof Profile", 200),
    ("A-301", "05 Sections & Details", "Longitudinal Section A-A — Through Core & Car Lift", 100),
    ("A-302", "05 Sections & Details", "Transverse Section B-B — Side Boundaries 60 to 66", 100),
    ("A-303", "05 Sections & Details", "Section C-C — Street Balcony & Living Interface", 100),
    ("A-304", "05 Sections & Details", "Section D-D — Rear Yard & Neighbour Sightline", 100),
    ("A-305", "05 Sections & Details", "Section E-E — Lift Shaft, Machine Space & Overrun", 50),
    ("A-306", "05 Sections & Details", "Section F-F — Dual Fire Stairs & Egress Path Study", 50),
    ("A-307", "05 Sections & Details", "Footpath-to-Lobby Threshold & Level Transition", 50),
    ("A-308", "05 Sections & Details", "Car Lift Portal Longitudinal Grade & Kerb Interface", 50),
    ("A-309", "05 Sections & Details", "Entry Cross-Fall, Strip Drain & Stormwater Capture", 50),
    ("A-310", "05 Sections & Details", "B1 Parking Clear Height, Transfer Beam & Services Zone", 50),
    ("A-501", "05 Sections & Details", "External Wall & Steel-Framed Slab Edge Detail", 10),
    ("A-502", "05 Sections & Details", "Balcony Edge, Balustrade & Bronze Louver Detail", 10),
    ("A-503", "05 Sections & Details", "Upper-Level Setback Terrace & Parapet Coping Detail", 10),
    ("A-801", "06 Materials & Visuals", "Street-Level Perspective — {street} Front", None),
    ("A-802", "06 Materials & Visuals", "Pedestrian View — From {east_no} {street} (East)", None),
    ("A-803", "06 Materials & Visuals", "Pedestrian View — From {west_no} {street} (West)", None),
    ("A-804", "06 Materials & Visuals", "Axonometric Massing — Street & East Context", None),
    ("A-805", "06 Materials & Visuals", "Rear Yard Perspective & Overshadowing Context", None),
    ("A-806", "06 Materials & Visuals", "Car Lift Portal & Roof Plant / Block Views", None),
    ("A-807", "06 Materials & Visuals", "External Finishes Schedule — EF-01 to EF-09", None),
    ("A-401", "07 Apartment Types", "Apartment Type 1BR — Enlarged Study (L1–L4)", 50),
    ("A-402", "07 Apartment Types", "Apartment Type 2BR Front — Enlarged Study", 50),
    ("A-403", "07 Apartment Types", "Apartment Type 2BR Rear & L9 Revised Variations", 50),
    ("A-404", "07 Apartment Types", "Apartment Type 3BR — Re-Planned Bed 3 >= 3.05 m", 50),
    ("A-405", "07 Apartment Types", "Adaptable Apartment — Pre & Post Adaptation", 50),
    ("A-406", "07 Apartment Types", "Livable Housing Layout & Wet-Area Turning Circles", 50),
    ("A-601", "07 Apartment Types", "Window, Door & Core Opening Schedule", 50),
    ("A-710", "08 Solar, Shadow & Ventilation", "Solar Access Analysis — Winter Solstice (18 Units)", 200),
    ("A-711", "08 Solar, Shadow & Ventilation", "Cross Ventilation Analysis — Natural Airflow (18 Units)", 200),
    ("A-712", "08 Solar, Shadow & Ventilation", "Winter Solstice Shadow Diagram — 9:00 AM", 500),
    ("A-713", "08 Solar, Shadow & Ventilation", "Winter Solstice Shadow Diagram — 12:00 PM", 500),
    ("A-714", "08 Solar, Shadow & Ventilation", "Winter Solstice Shadow Diagram — 3:00 PM", 500),
    ("A-715", "08 Solar, Shadow & Ventilation", "View From The Sun — 9:00 AM / 10:00 AM (21 June)", None),
    ("A-716", "08 Solar, Shadow & Ventilation", "View From The Sun — 11:00 AM / 12:00 PM (21 June)", None),
    ("A-717", "08 Solar, Shadow & Ventilation", "View From The Sun — 1:00 PM / 2:00 PM (21 June)", None),
    ("A-718", "08 Solar, Shadow & Ventilation", "View From The Sun — 3:00 PM (21 June)", None),
    ("A-720", "09 Height, Separation & Neighbours", "3D Building Envelope vs Provisional Control Box", 200),
    ("A-721", "09 Height, Separation & Neighbours", "Existing Ground to Roof & Parapet Height Check", 200),
    ("A-722", "09 Height, Separation & Neighbours", "Height Plane Penetration — Roof +2.55 m / Core +3.55 m", 200),
    ("A-723", "09 Height, Separation & Neighbours", "{east_no} {street} Separation & Visual Privacy Check", 200),
    ("A-724", "09 Height, Separation & Neighbours", "{west_no} {street} Separation & Visual Privacy Check", 200),
    ("A-725", "09 Height, Separation & Neighbours", "Neighbour Existing Windows & Solar Impact Screening", 200),
    ("A-726", "09 Height, Separation & Neighbours", "Neighbour Future Redevelopment Scenario Envelope", 500),
    ("A-701", "10 Area & Statistics", "Floor-by-Floor GFA Polygons & Setback Deductions", 200),
    ("A-702", "10 Area & Statistics", "Communal Open Space, Deep Soil & B1 Excavation Impact", 200),
    ("A-703", "10 Area & Statistics", "Unit Schedule, FSR Reconciliation & R04→R05 Delta", None),
    ("A-901", "11 Site Works & Services", "Entry Path Structure, Grades & Surface Drainage", 100),
    ("A-902", "11 Site Works & Services", "B1 Excavation Footprint (445.56 m²) & Shoring Plan", 200),
    ("A-903", "11 Site Works & Services", "Street Interface, Kerb & Service Crossover Section", 100),
    ("A-904", "11 Site Works & Services", "Sewer, Footing & Zone-of-Influence Interface", 100),
    ("A-905", "11 Site Works & Services", "Rear Yard Drainage, OSD Concept & Boundary Levels", 100),
    ("A-906", "11 Site Works & Services", "Boundary Retaining Walls, Fencing & Privacy Screens", 100),
    ("A-907", "11 Site Works & Services", "Fire Booster, Electrical Substation & Utility Tie-Ins", 100),
]

SHEET_INDEX = {row[0]: i + 1 for i, row in enumerate(SHEET_MANIFEST)}
SHEET_META = {row[0]: row for row in SHEET_MANIFEST}


def sheet_slug(sheet_id: str, profile: dict | None = None, max_len: int = 52) -> str:
    """Return a deterministic, human-readable ASCII filename slug for a sheet."""
    title = fill_for(profile, SHEET_META[sheet_id][2])
    text = (
        title.replace("&", " and ")
        .replace("→", " to ")
        .replace(">=", " ge ")
        .replace("²", "2")
        .replace("•", " ")
        .replace("—", " ")
        .replace("–", " ")
        .replace("-", " ")
        .replace("/", " ")
        .replace("+", " plus ")
    )
    text = text.replace(".", "p")
    text = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    if len(text) <= max_len:
        return text
    cut = text[:max_len]
    if "_" in cut and text[max_len] != "_":
        cut = cut.rsplit("_", 1)[0]
    return cut.strip("_")


def _svg_defs() -> str:
    return (
        "<defs>"
        '<pattern id="hatch-conc" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<path d="M0,4 L4,0 M1,1 L1.4,1.4 M3,2.8 L3.4,3.2" stroke="{M}" stroke-width="0.22"/>'
        "</pattern>"
        '<pattern id="hatch-brick" width="6" height="3" patternUnits="userSpaceOnUse">'
        f'<path d="M0,1.5 H6 M3,0 V1.5 M0,1.5 V3 M6,1.5 V3" stroke="{DARK_BRICK}" stroke-width="0.22" fill="none"/>'
        "</pattern>"
        '<pattern id="hatch-earth" width="6" height="6" patternUnits="userSpaceOnUse">'
        f'<path d="M0,3 L3,0 M3,6 L6,3 M0,6 L2,4" stroke="{M}" stroke-width="0.22"/>'
        "</pattern>"
        '<pattern id="hatch-insul" width="4" height="6" patternUnits="userSpaceOnUse">'
        f'<path d="M0,3 Q1,0 2,3 T4,3" stroke="{M}" stroke-width="0.25" fill="none"/>'
        "</pattern>"
        '<pattern id="hatch-steel" width="2.5" height="2.5" patternUnits="userSpaceOnUse">'
        f'<path d="M0,2.5 L2.5,0" stroke="{K}" stroke-width="0.35"/>'
        "</pattern>"
        '<pattern id="hatch-shadow" width="3" height="3" patternUnits="userSpaceOnUse">'
        f'<path d="M0,3 L3,0" stroke="{K}" stroke-width="0.25" opacity="0.35"/>'
        "</pattern>"
        "</defs>"
    )


class Sheet79:
    """A1 landscape (841 x 594 mm) SVG sheet for the 79-sheet R05 register."""

    def __init__(self, sheet_id: str, rev: str, profile: dict | None = None):
        sid, category, title, scale = SHEET_META[sheet_id]
        idx = SHEET_INDEX[sheet_id]
        profile = profile or {"address": "Unnamed site", "locality": "Location not set"}
        self.profile, self.tokens = profile, tokens(profile)
        title = self.fill(title)
        self.view = Viewport(sid, title, scale)
        self.category = category
        self.sheet_no = idx
        self.rev = rev
        self.links: list[tuple[float, float, float, float, str]] = []
        self.parts: list[str] = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="841mm" height="594mm" viewBox="0 0 841 594">',
            _svg_defs(),
        ]
        # Background & outer border
        self.box(0, 0, 841, 594, W)
        self.box(12, 12, 817, 570, "none", K, 0.45)
        # Header band
        self.box(12, 12, 6, 34, T)
        self.txt(
            26,
            24,
            f"AIYO  /  ARCHITECTURE  •  {profile['locality'].upper()}  •  {category.upper()}",
            3.5,
            T,
            b=True,
        )
        code = profile.get("option_code", "")
        self.txt(26, 39, f"{short_address(profile)} · {code}" if code else f"{profile['address']} — G+9 Apartment", 9.5, K, b=True)
        self.txt(628, 36, title, 7.6, K, "end", True)
        self.line(12, 46, 829, 46, K, 0.5)
        self.line(640, 12, 640, 582, K, 0.5)
        self.line(12, 542, 829, 542, K, 0.5)
        # Top right status block
        self.txt(653, 25, f"{profile.get('option_title') or 'APT_G9  /  B1 EV + A2 STACK'}  /  {rev}", 3.7, M, b=True)
        self.txt(653, 39, "CONCEPT REVIEW", 7.8, R, b=True)
        # Footer band
        self.txt(
            24,
            557,
            "CLASS 2  /  G+9 + B1 (EV LATERAL STUDY)  •  INTERNAL STUDY  /  NOT FOR DA OR CONSTRUCTION",
            4.2,
            R,
            b=True,
        )
        self.txt(
            24,
            572,
            f"Source: APT_9S R01 + APT_G9_EV_{rev} + Facade_R02  /  Local datum G=0.000 m  /  Survey & sign-off pending",
            3.7,
            M,
        )
        scale_lbl = f"1:{scale}" if scale else "NTS"
        self.txt(385, 557, f"A1  /  {scale_lbl}  /  PRINT 100%", 4.2, K, b=True)
        self.txt(385, 572, "Dimensions in mm  •  Levels in m  •  AS 1100.301 basis", 3.6, M)
        # 100 mm paper check bar (exact x=520..620, y=558..560)
        self.box(520, 558, 100, 2, K)
        for i in range(0, 100, 20):
            self.box(520 + i, 558, 10, 2, W, K, 0.2)
        self.txt(520, 569, "100 mm paper check bar (measure at 100%)", 3.4, M)
        # Sheet number & INDEX return link
        self.txt(653, 556, f"SHEET {idx:02d} OF 79  /  {rev}", 3.8, T, b=True)
        self.txt(653, 574, sid, 12.5, K, b=True)
        self.txt(816, 569, "INDEX ↗", 4.8, T, "end", True)
        if sid != "A-000":
            self.links.append((770, 550, 52, 28, "A-000"))
        self.cursor = 64.0

    def fill(self, text: str) -> str:
        return fill(self.tokens, text)

    def render_file(self, view: str) -> str:
        """File name of a facade render recorded in the case profile."""
        return self.profile.get("renders", {}).get(view, f"{view}.png")

    def txt(
        self,
        x: float,
        y: float,
        value,
        size: float = 4.0,
        c: str = K,
        a: str = "start",
        b: bool = False,
        rot: float = 0,
    ):
        tf = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else ""
        self.parts.append(
            f'<text x="{x:.2f}" y="{y:.2f}"{tf} fill="{c}" '
            f'font-family="Arial" font-size="{size}" '
            f'text-anchor="{a}" font-weight="{700 if b else 400}">{escape(self.fill(str(value)))}</text>'
        )

    def box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: str = "none",
        stroke: str = "none",
        lw: float = 0.3,
        dash: str = "none",
        opacity: float = 1.0,
    ):
        da = f' stroke-dasharray="{dash}"' if dash != "none" else ""
        op = f' fill-opacity="{opacity}"' if opacity < 1.0 else ""
        self.parts.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'fill="{fill}"{op} stroke="{stroke}" stroke-width="{lw}"{da}/>'
        )

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        c: str = K,
        lw: float = 0.3,
        dash: str = "none",
    ):
        da = f' stroke-dasharray="{dash}"' if dash != "none" else ""
        self.parts.append(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{c}" stroke-width="{lw}"{da}/>'
        )

    def poly(
        self,
        pts: list[tuple[float, float]],
        fill: str = "none",
        stroke: str = K,
        lw: float = 0.35,
        dash: str = "none",
        opacity: float = 1.0,
    ):
        da = f' stroke-dasharray="{dash}"' if dash != "none" else ""
        op = f' fill-opacity="{opacity}"' if opacity < 1.0 else ""
        pstr = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.parts.append(
            f'<polygon points="{pstr}" fill="{fill}"{op} stroke="{stroke}" stroke-width="{lw}"{da}/>'
        )

    def polyline(
        self,
        pts: list[tuple[float, float]],
        stroke: str = K,
        lw: float = 0.4,
        dash: str = "none",
    ):
        da = f' stroke-dasharray="{dash}"' if dash != "none" else ""
        pstr = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.parts.append(
            f'<polyline points="{pstr}" fill="none" stroke="{stroke}" stroke-width="{lw}"{da}/>'
        )

    def circ(self, x: float, y: float, r: float, fill: str = W, c: str = K, lw: float = 0.35):
        self.parts.append(
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{c}" stroke-width="{lw}"/>'
        )

    def path(self, d: str, fill: str = "none", stroke: str = K, lw: float = 0.35, dash: str = "none"):
        da = f' stroke-dasharray="{dash}"' if dash != "none" else ""
        self.parts.append(
            f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{lw}"{da}/>'
        )

    def image(self, path: Path, x: float, y: float, w: float, h: float):
        if not path.exists():
            self.box(x, y, w, h, S, G, 0.4)
            self.txt(x + w / 2, y + h / 2, f"Missing image: {path.name}", 4.5, M, "middle")
            return
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
        self.parts.append(
            f'<image x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'preserveAspectRatio="xMidYMid meet" href="data:{mime};base64,{b64}"/>'
        )

    def banner(self, text: str, alert: bool = False):
        bg = B if alert else S
        fg = R if alert else T
        self.box(24, 54, 602, 11, bg, fg, 0.35)
        self.txt(30, 61.2, text, 3.7, fg, b=True)

    def note(self, title: str, body: str, c: str = T):
        y = self.cursor
        self.line(653, y, 816, y, c, 0.5)
        self.txt(653, y + 9, title, 4.4, c, b=True)
        lines = wrap(self.fill(body), 48)
        for i, s in enumerate(lines):
            self.txt(653, y + 17 + i * 5.6, s, 3.6, K)
        self.cursor = y + 26 + len(lines) * 5.6

    def key_plan(self, highlight: str = "building"):
        x, y, w, h = 653, 452, 163, 76
        self.box(x, y, w, h, S, G, 0.35)
        self.txt(x + 6, y + 8, "KEY PLAN (NTS)  •  {STREET_SHORT} FRONTAGE", 3.1, M, b=True)
        cx, cy = x + 71, y + 15
        self.box(cx, cy, 20, 46, W, K, 0.4)
        self.box(cx + 3.5, cy + 7, 13, 32, P if highlight != "b1" else B, T if highlight != "b1" else R, 0.45)
        if highlight == "front":
            self.line(cx + 3.5, cy + 39, cx + 16.5, cy + 39, R, 1.2)
        elif highlight == "rear":
            self.line(cx + 3.5, cy + 7, cx + 16.5, cy + 7, R, 1.2)
        elif highlight == "east":
            self.line(cx + 3.5, cy + 7, cx + 3.5, cy + 39, R, 1.2)
        elif highlight == "west":
            self.line(cx + 16.5, cy + 7, cx + 16.5, cy + 39, R, 1.2)
        elif highlight == "core":
            self.box(cx + 5.5, cy + 19, 9, 8, R, K, 0.35)
        self.txt(cx - 8, cy + 25, "{east_no}", 3.0, M, "end")
        self.txt(cx + 28, cy + 25, "{west_no}", 3.0, M)
        self.txt(cx + 10, cy + 54, "{STREET_SHORT}", 3.0, M, "middle")

    def dim(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        label: str,
        offset: float = 0.0,
        c: str = K,
    ):
        vert = abs(x1 - x2) < 1e-6
        self.line(x1, y1, x2, y2, M, 0.25)
        for ax, ay in [(x1, y1), (x2, y2)]:
            self.line(ax - 1.3, ay + 1.3, ax + 1.3, ay - 1.3, K, 0.5)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if vert:
            self.txt(mx - 2.4 + offset, my, label, 3.3, c, "middle", rot=-90)
        else:
            self.txt(mx, my - 2.0 + offset, label, 3.3, c, "middle")

    def ref(self, x: float, y: float, tag: str, target_sheet: str):
        self.circ(x, y, 7.5, W, T, 0.45)
        self.line(x - 6.8, y, x + 6.8, y, T, 0.35)
        self.txt(x, y - 1.4, tag, 3.4, T, "middle", True)
        self.txt(x, y + 4.4, target_sheet, 2.9, T, "middle")
        self.links.append((x - 8, y - 8, 16, 16, target_sheet))

    def north(self, x: float = 598, y: float = 95, angle_deg: float = 180.0):
        # Default angle_deg=180 points DOWN toward street frontage (y=0 North in design_parameters.json).
        self.parts.append(f'<g transform="translate({x:.2f},{y:.2f}) rotate({angle_deg:.1f})">')
        self.poly([(0, -17), (5.5, 5), (0, 1.5), (-5.5, 5)], T, T, 0.3)
        self.parts.append("</g>")
        label = "PROJECT N" if abs(angle_deg - 180.0) < 1e-3 else "N*"
        self.txt(x, y - 20, label, 3.3, T, "middle", True)
        self.txt(x, y + 23, "INDICATIVE", 2.7, T, "middle")

    def grid_plan(self, x: float, y: float, w: float, h: float):
        for i, lbl in enumerate("ABC"):
            gx = x + i * w / 2
            self.line(gx, y - 15, gx, y + h + 8, G, 0.2, LINES["axis"])
            self.circ(gx, y - 20, 4.5, W, K, 0.35)
            self.txt(gx, y - 18.7, lbl, 3.6, K, "middle", True)
        for i, dy in enumerate([0.0, 106.8, 160.4, h]):
            gy = y + dy
            self.line(x - 18, gy, x + w + 12, gy, G, 0.2, LINES["axis"])
            self.circ(x - 23, gy, 4.5, W, K, 0.35)
            self.txt(x - 23, gy + 1.3, str(i + 1), 3.6, K, "middle", True)

    def table(
        self,
        x: float,
        y: float,
        cols: list[tuple[str, float]],
        rows: list[list[str]],
        row_h: float = 7.2,
        font_size: float = 3.4,
    ):
        total_w = sum(w for _, w in cols)
        self.box(x, y, total_w, row_h + 1.2, K)
        cx = x
        for hdr, w in cols:
            self.txt(cx + 2.5, y + row_h - 1.4, hdr, font_size, W, b=True)
            cx += w
        cy = y + row_h + 1.2
        for ri, row in enumerate(rows):
            bg = S if ri % 2 == 1 else W
            if ri == len(rows) - 1 and row and str(row[0]).upper().startswith("TOTAL"):
                bg = P
            self.box(x, cy, total_w, row_h, bg, G, 0.2)
            cx = x
            for ci, (_, w) in enumerate(cols):
                val = row[ci] if ci < len(row) else ""
                is_bold = bg == P or ci == 0
                self.txt(cx + 2.5, cy + row_h - 2.0, val, font_size, K, b=is_bold)
                cx += w
            cy += row_h
        return cy

    def save(self, path: Path):
        path.write_text("".join(self.parts) + "</svg>", encoding="utf-8")

from html import escape
from textwrap import wrap

from aiyo_all_countries_shared.drawing import Viewport
from aiyo_au_shared.as1100 import LINES

K = "#142f39"
M = "#526d74"
T = "#00776f"
P = "#d8ede6"
S = "#eef3f2"
G = "#afc1c2"
R = "#b44926"
B = "#f6e7d9"
W = "white"


class Page:
    def __init__(self, number, title, scale, rev, profile=None):
        profile = profile or {"address": "Study", "locality": "NSW"}
        self.view = Viewport("A-" + number, title, scale)
        self.links = []
        self.parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="841mm" height="594mm" viewBox="0 0 841 594">'
        ]
        self.box(0, 0, 841, 594, W)
        self.box(12, 12, 817, 570, "none", K, 0.45)
        self.box(12, 12, 6, 34, T)
        self.txt(
            26,
            27,
            "AIYO     /     ARCHITECTURE                                      "
            + profile["locality"].upper(),
            4,
            T,
            b=True,
        )
        self.txt(26, 40, profile["address"], 10, b=True)
        self.txt(626, 36, title, 9, K, "end", True)
        self.line(12, 46, 829, 46, K, 0.5)
        self.line(640, 12, 640, 582, K, 0.5)
        self.line(12, 542, 829, 542, K, 0.5)
        self.txt(653, 27, "APT_G9    /    A2 STACK     +     " + rev, 4, M, b=True)
        self.txt(653, 40, "CONCEPT REVIEW", 8, R, b=True)
        self.txt(
            24,
            557,
            "CLASS 2     /     G + 9      •      INTERNAL STUDY      /      NOT FOR DA OR CONSTRUCTION",
            4.5,
            R,
            b=True,
        )
        self.txt(
            24,
            573,
            "Source   APT_9S  R01     /     Local datum     /     Survey and orientation unverified     /     Reviewer pending",
            4.1,
            M,
        )
        self.txt(
            387,
            557,
            "A1     /     "
            + ("1:" + str(scale) if scale else "NTS")
            + "     /     PRINT 100%",
            4.3,
            b=True,
        )
        self.txt(387, 573, "Dimensions in mm   •   Levels in m", 4, M)
        self.box(520, 558, 100, 2, K)
        for i in range(0, 100, 20):
            self.box(520 + i, 558, 10, 2, W, K, 0.2)
        self.txt(520, 569, "100 mm paper check", 3.6)
        self.txt(653, 558, "DRAWING   /   " + rev, 4, T, b=True)
        self.txt(653, 575, self.view.sheet, 13, b=True)
        self.txt(816, 570, "INDEX   ↗", 5, T, "end", True)
        self.links.append((770, 550, 52, 28, "A-000"))
        self.cursor = 68

    def txt(self, x, y, value, size=4.3, c=K, a="start", b=False, rot=0):
        self.parts.append(
            f'<text x="{x}" y="{y}" transform="rotate({rot} {x} {y})" fill="{c}" font-family="Arial" font-size="{size}" text-anchor="{a}" font-weight="{700 if b else 400}">{escape(str(value))}</text>'
        )

    def box(self, x, y, w, h, fill="none", stroke="none", lw=0.3):
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{lw}"/>'
        )

    def line(self, x, y, X, Y, c=K, lw=0.3, dash="none"):
        self.parts.append(
            f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{c}" stroke-width="{lw}" stroke-dasharray="{dash}"/>'
        )

    def poly(self, pts, color, stroke=K, lw=0.35):
        self.parts.append(
            '<polygon points="'
            + " ".join(f"{x},{y}" for x, y in pts)
            + f'" fill="{color}" stroke="{stroke}" stroke-width="{lw}"/>'
        )

    def circ(self, x, y, r, fill=W, c=K):
        self.parts.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{c}" stroke-width=".35"/>'
        )

    def note(self, title, body, c=T):
        y = self.cursor
        self.line(653, y, 816, y, c, 0.55)
        self.txt(653, y + 11, title, 5.3, c, b=True)
        for i, s in enumerate(wrap(body, 65)):
            self.txt(653, y + 22 + i * 7, s, 4.45)
        self.cursor = y + 39 + i * 7
        if self.cursor > 551:
            raise ValueError(title)

    def dim(self, x, y, X, Y, label):
        v = x == X
        self.line(x, y, X, Y, M, 0.22)
        for a, b in [(x, y), (X, Y)]:
            self.line(a - 1.5, b + 1.5, a + 1.5, b - 1.5, K, 0.55)
        self.txt(
            (x + X) / 2 - 2 * v,
            (y + Y) / 2 - 2 * (not v),
            label,
            3.5,
            K,
            "middle",
            rot=-90 * v,
        )

    def ref(self, x, y, tag, num, door=False):
        if door:
            self.box(x - 8, y - 8, 16, 16, W, T)
        else:
            self.circ(x, y, 9, W, T)
        self.line(x - 8, y, x + 8, y, T)
        self.txt(x, y - 1.5, tag[0] if door else tag, 3.7, T, "middle", True)
        self.txt(x, y + 5, num if not door else tag[1:], 3.3, T, "middle")
        self.links.append((x - 10, y - 10, 20, 20, "A-" + num))

    def north(self, x=585, y=100):
        self.poly([(x - 8, y - 24), (x + 7, y + 3), (x, y), (x - 5, y + 7)], T, T)
        self.txt(x - 10, y - 28, "N*", 5, T, "middle", True)
        self.txt(x, y + 15, "INDICATIVE", 3.2, T, "middle")

    def grid(self, x, y, w, h):
        for i, t in enumerate("ABC"):
            X = x + i * w / 2
            self.line(X, y - 19, X, y + h + 8, G, 0.2, LINES["axis"])
            self.circ(X, y - 24, 5)
            self.txt(X, y - 22.6, t, 4, K, "middle")
        for i, d in enumerate([0, 106.8, 160.4, h]):
            self.line(x - 22, y + d, x + w + 15, y + d, G, 0.2, LINES["axis"])
            self.circ(x - 27, y + d, 5)
            self.txt(x - 27, y + d + 1.4, i + 1, 4, K, "middle")

    def save(self, path):
        path.write_text("".join(self.parts) + "</svg>")

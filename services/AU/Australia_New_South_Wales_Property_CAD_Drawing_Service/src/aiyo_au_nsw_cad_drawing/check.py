import subprocess

from aiyo_all_countries_shared.drawing import DrawingError
from aiyo_au_shared.as1100 import PAPER, SCALES
from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link

PT = 72 / 25.4
WIDTH, HEIGHT = PAPER["A1"]


def check_refs(pages):
    ids = [p.view.sheet for p in pages]
    if len(set(ids)) != len(ids):
        raise DrawingError("Duplicate sheet")
    for p in pages:
        if p.view.scale and not any(p.view.scale in s for s in SCALES.values()):
            raise DrawingError("Scale outside profile")
        for *_, target in p.links:
            if target not in ids:
                raise DrawingError("Broken link " + target)
    return ids


def bind(source, pages, target):
    ids = check_refs(pages)
    reader = PdfReader(source)
    if len(reader.pages) != len(ids):
        raise DrawingError("Page count changed")
    writer = PdfWriter()
    for pg in reader.pages:
        if (
            abs(float(pg.mediabox.width) / PT - WIDTH) > 0.35
            or abs(float(pg.mediabox.height) / PT - HEIGHT) > 0.35
        ):
            raise DrawingError("Expected A1 landscape")
        pg.mediabox.upper_right = (WIDTH * PT, HEIGHT * PT)
        pg.cropbox = pg.mediabox
        pg.trimbox = pg.mediabox
        writer.add_page(pg)
    for i, p in enumerate(pages):
        writer.add_outline_item(p.view.sheet + "   " + p.view.title, i)
        for x, y, w, h, t in p.links:
            writer.add_annotation(
                i,
                Link(
                    rect=(
                        x * PT,
                        (HEIGHT - y - h) * PT,
                        (x + w) * PT,
                        (HEIGHT - y) * PT,
                    ),
                    target_page_index=ids.index(t),
                ),
            )
    writer.add_metadata({"/Title": "G+9 | Concept review", "/Author": "AIYO"})
    writer.write(target)


def measure(source, page, x, y, w, h):
    data = subprocess.check_output(
        [
            "pdftoppm",
            "-singlefile",
            "-f",
            str(page),
            "-l",
            str(page),
            "-gray",
            "-r",
            "254",
            "-x",
            str(x),
            "-y",
            str(y),
            "-W",
            str(w),
            "-H",
            str(h),
            str(source),
        ]
    )
    pixels = data.split(b"\n", 3)[3]
    return (
        max(sum(v < 145 for v in pixels[i : i + w]) for i in range(0, len(pixels), w))
        / 10
    )


class PDFCheck:
    def validate(self, source, views):
        pdf = PdfReader(source)
        if len(pdf.pages) != len(views) or len(pdf.outline) != len(views):
            raise DrawingError("Incomplete register")
        self.results = {}
        for i, (pg, v) in enumerate(zip(pdf.pages, views)):
            text = pg.extract_text()
            if (
                v.sheet not in text
                or "CONCEPT REVIEW" not in text
                or "NOT FOR DA" not in text
            ):
                raise DrawingError("Sheet identity or status missing " + v.sheet)
            if (
                v.sheet
                in ("A-040", "A-100", "A-101", "A-102", "A-103", "A-150", "A-401")
                and "INDICATIVE" not in text
            ):
                raise DrawingError("No provisional north mark")
            length = measure(source, i + 1, 5170, 5575, 1060, 35)
            if abs(length - 100) > 0.3:
                raise DrawingError(f"{v.sheet} paper check {length}")
            self.results[v.sheet] = {
                "paper_check_mm": length,
                "links": len(pg.annotations or []),
            }
            for item in pg.annotations or []:
                dest = item.get_object()["/Dest"][0]
                if dest not in [page.indirect_reference for page in pdf.pages]:
                    raise DrawingError("Invalid destination")


def check_dimensions(source, views):
    import statistics

    results = {}
    for sheet, x, y, expected in [
        ("A-040", 390, 375, 86),
        ("A-102", 246, 117, 112),
        ("A-401", 62, 139, 224),
        ("A-501", 233, 112, 20),
    ]:
        page = next(i for i, v in enumerate(views, 1) if v.sheet == sheet)
        w = expected * 10 + 60
        data = subprocess.check_output(
            [
                "pdftoppm",
                "-singlefile",
                "-f",
                str(page),
                "-l",
                str(page),
                "-r",
                "254",
                "-gray",
                "-x",
                str(x * 10 - 30),
                "-y",
                str(y * 10 - 13),
                "-W",
                str(w),
                "-H",
                "26",
                str(source),
            ]
        )
        pixels = data.split(b"\n", 3)[3]
        spans = []
        for j in range(26):
            row = pixels[j * w : (j + 1) * w]
            left = [k for k in range(60) if row[k] < 145]
            right = [k for k in range(w - 60, w) if row[k] < 145]
            if 0 < len(left) < 15 and 0 < len(right) < 15:
                spans.append((statistics.mean(right) - statistics.mean(left)) / 10)
        if len(spans) < 8 or abs(statistics.median(spans) - expected) > 0.25:
            raise DrawingError("Dimension tick mismatch " + sheet)
        results[sheet] = round(statistics.median(spans), 2)
    return results

"""Developer-experience CLI commands for aiyo-draw: list-sheets, preview, new-sheet."""

from __future__ import annotations

import argparse
import json
import re
from html import escape
from pathlib import Path

from aiyo_all_countries_shared.drawing import (
    REGISTRY,
    DrawingError,
    SheetContext,
    SheetPlugin,
)

from .full79 import PLUGIN_PACKAGE
from .model import BuildingModel
from .options import discover_options, read_option
from .register79 import SHEET_META, sheet_slug

VALID_DISCIPLINES = ("arch", "struct", "civil", "fire", "mech", "land")


def _sample_ev_slots() -> list[dict]:
    """Synthetic 18-bay lateral-transfer EV slot layout matching APT_G9_EV_R04.json."""
    cols = [-6.55, -4.41, -2.27, -0.13, 2.01, 4.15, 6.29]
    coords: list[tuple[float, float]] = [
        *[(-6.55 + i * 2.14, 8.9) for i in range(4)],
        (6.29, 8.9),
        *[(-6.55 + i * 2.14, 20.1) for i in range(6)],
        *[(c, 30.7) for c in cols],
    ]
    return [
        {"id": f"P{i:02d}", "x": round(x, 2), "y": y, "path": [[2.8, 8.9], [x, y]]}
        for i, (x, y) in enumerate(coords, start=1)
    ]


def sample_context(rev: str = "R00") -> SheetContext:
    """Build an offline synthetic G+9 Stack fixture for zero-config sheet preview."""
    mix = (
        [[]]
        + [[["1BR", 55], ["2BR", 75]]] * 4
        + [[["2BR", 75], ["3BR", 95]]] * 4
        + [[["2BR", 75], ["2BR", 75]]]
    )
    levels = [
        {
            "id": "G" if not i else f"L{i}",
            "height_m": 3.15 if i else 2.8,
            "elevation_m": 2.8 + (i - 1) * 3.15 if i else 0,
            "rear_setback_m": 6,
            "dwellings": units,
        }
        for i, units in enumerate(mix)
    ]
    model = BuildingModel(
        {
            "study_id": "APT_9S",
            "length_unit": "m",
            "revision": "R01",
            "site": {
                "area_m2": 655.9,
                "vertices": [
                    [0.0, 0.0],
                    [17.2, 0.521],
                    [17.2, 38.653],
                    [9.655, 38.432],
                    [0.0, 38.148],
                ],
            },
            "design": {
                "x": 3.0,
                "y": 5.43,
                "width": 11.2,
                "core": [1.68, 10.68, 7.84, 5.36],
                "levels": levels,
            },
        },
        {
            "address": "64 Union Road (Sample Fixture)",
            "option_code": "DEMO-G9",
            "option_title": "Sample apartment G+9",
            "street": "Union Road",
            "locality": "Penrith NSW 2750",
            "lot": "Lot P DP 152527",
            "east": "60",
            "west": "66",
            "rear": "Vista Street",
            "historical": [],
            "preview_top": 32.15,
        },
    )
    return SheetContext(
        model=model,
        revision=rev,
        ev={"slots": _sample_ev_slots()},
        facade_dir=None,
    )


def _context_from_study(study: Path, rev: str) -> SheetContext:
    root = study.resolve()
    legacy_params = root / "CADs" / "Parameters"
    clean_params = root / "03_Development_Options" / "Option_G9_Apartment" / "01_Parameters"
    params_dir = clean_params if (clean_params / "design_parameters.json").is_file() else legacy_params
    source = params_dir / "design_parameters.json"
    profile_path = params_dir / "drawing_profile.json"
    ev_path = params_dir / "APT_G9_EV_R04.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    model = BuildingModel(json.loads(source.read_text(encoding="utf-8")))
    model.profile = profile
    if "study" in discover_options(study):
        option = read_option(study, "study")[1]
        profile |= {"option_code": option.get("code", ""), "option_title": option["title"]}
    site_model = root / "02_Site_Intelligence" / "existing_site_model" / "existing_site_model.json"
    if site_model.is_file():
        frame = json.loads(site_model.read_text(encoding="utf-8"))["frame"]
        model.source["site_frame"] = {"bearing_true_deg": frame["site_bearing_true_deg"]}
    ev = json.loads(ev_path.read_text(encoding="utf-8")) if ev_path.exists() else {"slots": []}
    facade_dir = root / "CADs" / "Review" / "Facade_R02"
    return SheetContext(
        model=model,
        revision=rev,
        ev=ev,
        facade_dir=facade_dir if facade_dir.is_dir() else None,
    )


def list_sheets_cmd(discipline: str | None = None) -> list[SheetPlugin]:
    """Discover and return registered sheet plugins sorted by sheet_id."""
    REGISTRY.discover(PLUGIN_PACKAGE)
    return REGISTRY.list_plugins(discipline=discipline)


def _format_plugins_table(plugins: list[SheetPlugin]) -> str:
    if not plugins:
        return "No sheet plugins found."
    lines = [
        f"{'SHEET':<8} {'DISC':<8} {'JURIS':<8} {'SCALE':<7} {'TITLE (EN / ZH)'}",
        "-" * 92,
    ]
    for p in plugins:
        sc = f"1:{p.meta.scale}" if p.meta.scale else "NTS"
        lines.append(
            f"{p.meta.sheet_id:<8} {p.meta.discipline:<8} {p.meta.jurisdiction:<8} "
            f"{sc:<7} {p.meta.title_en} / {p.meta.title_zh}"
        )
    return "\n".join(lines)


def preview_sheet(
    sheet_id: str,
    out_dir: Path,
    study: Path | None = None,
    rev: str = "R00",
) -> tuple[Path, Path]:
    """Render a single sheet SVG and self-contained HTML preview viewer."""
    REGISTRY.discover(PLUGIN_PACKAGE)
    ctx = _context_from_study(study, rev) if study is not None else sample_context(rev)
    plugin = REGISTRY.get(sheet_id)
    page = plugin.render(ctx)
    slug = (
        sheet_slug(sheet_id)
        if sheet_id in SHEET_META
        else re.sub(r"[^A-Za-z0-9]+", "_", plugin.meta.title_en).strip("_")[:52]
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    svg_path = out_dir / f"{sheet_id}_{slug}_{rev}.svg"
    page.save(svg_path)
    svg_content = svg_path.read_text(encoding="utf-8")

    html_path = out_dir / f"preview_{sheet_id}_{rev}.html"
    title = escape(f"aiyo-draw preview — {sheet_id} ({rev})")
    html_path.write_text(
        "<!doctype html>"
        "<html lang='en'><head><meta charset='utf-8'>"
        f"<title>{title}</title>"
        "<style>"
        "body{margin:0;background:#1e2930;font-family:Arial,sans-serif;color:#e6eef0}"
        "header{padding:10px 18px;background:#142f39;display:flex;justify-content:space-between;align-items:center;font-size:13px}"
        "main{padding:20px;display:flex;justify-content:center}"
        "main svg{width:min(96vw,1400px);height:auto;background:#fff;box-shadow:0 8px 30px rgba(0,0,0,.45)}"
        "</style></head><body>"
        f"<header><strong>{title}</strong><span>A1 Landscape (841 × 594 mm) · {escape(svg_path.name)}</span></header>"
        f"<main>{svg_content}</main></body></html>",
        encoding="utf-8",
    )
    return svg_path, html_path


def _title_to_snake(title_en: str, max_len: int = 40) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", title_en.lower()).strip("_")
    if len(slug) <= max_len:
        return slug or "sheet"
    cut = slug[:max_len]
    if "_" in cut and slug[max_len] != "_":
        cut = cut.rsplit("_", 1)[0]
    return cut.strip("_") or "sheet"


def scaffold_sheet(
    discipline: str,
    sheet_id: str,
    title_en: str,
    title_zh: str,
    scale: int | None,
    out_dir: Path,
) -> Path:
    """Generate a starter one-sheet-per-file Python plugin without overwriting."""
    if discipline not in VALID_DISCIPLINES:
        raise DrawingError(f"Unsupported discipline '{discipline}'. Choose from: {', '.join(VALID_DISCIPLINES)}")
    if not re.fullmatch(r"[A-Z]-[0-9]{3}", sheet_id):
        raise DrawingError(f"Invalid sheet_id '{sheet_id}'. Expected format like S-101 or A-404.")

    id_lower = sheet_id.lower().replace("-", "")
    slug = _title_to_snake(title_en)
    target_dir = out_dir / discipline
    target_dir.mkdir(parents=True, exist_ok=True)
    init_file = target_dir / "__init__.py"
    if not init_file.exists():
        init_file.write_text(f'"""{discipline} ({sheet_id[0]}-*) sheet plugins."""\n', encoding="utf-8")

    out_path = target_dir / f"{id_lower}_{slug}.py"
    if out_path.exists():
        raise DrawingError(f"Refusing to overwrite existing sheet plugin: {out_path}")

    scale_repr = "None" if scale is None else str(scale)
    scale_label = "NTS" if scale is None else f"1:{scale}"
    code = f'''"""{sheet_id}: {title_en} ({scale_label}) sheet plugin."""

from __future__ import annotations

from html import escape
from pathlib import Path

from aiyo_all_countries_shared.drawing import SheetContext, Viewport, register_sheet


class _SimpleSheet:
    """Minimal A1 landscape SVG sheet wrapper for standalone discipline plugins."""

    def __init__(self, sheet_id: str, title: str, scale: int | None, rev: str) -> None:
        self.view = Viewport(sheet_id, title, scale)
        self.links: list[tuple[float, float, float, float, str]] = []
        self.parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="841mm" height="594mm" viewBox="0 0 841 594">',
            '<rect x="0" y="0" width="841" height="594" fill="#ffffff"/>',
            '<rect x="12" y="12" width="817" height="570" fill="none" stroke="#142f39" stroke-width="0.45"/>',
            f'<text x="26" y="34" font-family="Arial" font-size="8" font-weight="700" fill="#142f39">{{escape(sheet_id)}} — {{escape(title)}}</text>',
            f'<text x="816" y="34" font-family="Arial" font-size="6" font-weight="700" fill="#b44926" text-anchor="end">CONCEPT REVIEW / {{escape(rev)}}</text>',
            '<line x1="12" y1="46" x2="829" y2="46" stroke="#142f39" stroke-width="0.5"/>',
            '<text x="24" y="568" font-family="Arial" font-size="4.2" fill="#b44926" font-weight="700">NOT FOR DA OR CONSTRUCTION</text>',
            f'<text x="816" y="568" font-family="Arial" font-size="4" fill="#526d74" text-anchor="end">Scale {escape(scale_label)}</text>',
        ]

    def save(self, path: Path) -> None:
        path.write_text("".join(self.parts) + "</svg>", encoding="utf-8")


@register_sheet(
    sheet_id={sheet_id!r},
    discipline={discipline!r},
    jurisdiction="au-nsw",
    scale={scale_repr},
    title_en={title_en!r},
    title_zh={title_zh!r},
    regulations=(),
)
def render(ctx: SheetContext) -> _SimpleSheet:
    """Render {sheet_id} ({title_en}). Replace placeholder box with parametric geometry."""
    sheet = _SimpleSheet({sheet_id!r}, {title_en!r}, {scale_repr}, ctx.revision)
    sheet.parts.append(
        '<rect x="60" y="90" width="520" height="380" fill="#eef3f2" stroke="#00776f" stroke-width="0.5" stroke-dasharray="4 2"/>'
        f'<text x="320" y="280" font-family="Arial" font-size="6" fill="#00776f" text-anchor="middle">TODO: Implement {escape(sheet_id)} geometry from ctx.model</text>'
    )
    return sheet
'''
    out_path.write_text(code, encoding="utf-8")
    return out_path


def _revision(value: str) -> str:
    if not re.fullmatch("R[0-9]{2}", value):
        raise argparse.ArgumentTypeError("use Rnn, such as R01")
    return value


def run_dev_cli(argv: list[str]) -> int:
    """Dispatch ``list-sheets``, ``preview``, or ``new-sheet`` CLI subcommands."""
    cmd = argv[0]
    rest = argv[1:]

    if cmd == "list-sheets":
        parser = argparse.ArgumentParser(prog="aiyo-draw list-sheets")
        parser.add_argument("--discipline", choices=VALID_DISCIPLINES, default=None)
        args = parser.parse_args(rest)
        plugins = list_sheets_cmd(discipline=args.discipline)
        print(_format_plugins_table(plugins))
        return 0

    if cmd == "preview":
        parser = argparse.ArgumentParser(prog="aiyo-draw preview")
        parser.add_argument("sheet_id", help="Sheet ID, e.g. A-151")
        parser.add_argument("--out", type=Path, default=Path(".aiyo_preview"))
        parser.add_argument("--study", type=Path, default=None)
        parser.add_argument("--revision", default="R00")
        args = parser.parse_args(rest)
        svg_path, html_path = preview_sheet(
            args.sheet_id, args.out, study=args.study, rev=args.revision
        )
        print(f"SVG:  {svg_path}")
        print(f"HTML: {html_path}")
        return 0

    if cmd == "new-sheet":
        parser = argparse.ArgumentParser(prog="aiyo-draw new-sheet")
        parser.add_argument("--discipline", required=True, choices=VALID_DISCIPLINES)
        parser.add_argument("--id", required=True, dest="sheet_id")
        parser.add_argument("--title", required=True, dest="title_en")
        parser.add_argument("--title-zh", default="", dest="title_zh")
        parser.add_argument("--scale", type=int, default=100)
        parser.add_argument("--nts", action="store_true")
        parser.add_argument(
            "--out",
            type=Path,
            default=Path(__file__).resolve().parent / "sheets",
        )
        args = parser.parse_args(rest)
        scale = None if args.nts else args.scale
        created = scaffold_sheet(
            discipline=args.discipline,
            sheet_id=args.sheet_id,
            title_en=args.title_en,
            title_zh=args.title_zh or args.title_en,
            scale=scale,
            out_dir=args.out,
        )
        print(f"Created plugin: {created}")
        return 0

    if cmd == "serve":
        from .catalog import serve_catalog

        parser = argparse.ArgumentParser(prog="aiyo-draw serve")
        parser.add_argument("--host", default="127.0.0.1")
        parser.add_argument("--port", type=int, default=8765)
        parser.add_argument("--revision", default="R00")
        parser.add_argument("--study", type=Path, default=None)
        args = parser.parse_args(rest)
        serve_catalog(
            host=args.host,
            port=args.port,
            rev=args.revision,
            study=args.study,
        )
        return 0

    if cmd == "option-sheets":
        from aiyo_au_nsw_shared.functions.open_pdf_studio import Chrome

        from .option_sheets import write_option_sheets

        parser = argparse.ArgumentParser(prog="aiyo-draw option-sheets")
        parser.add_argument("--study", type=Path, required=True)
        parser.add_argument("--option", required=True, help="option_id from option.json")
        parser.add_argument("--revision", required=True, type=_revision)
        parser.add_argument("--no-pdf", action="store_true", help="skip the PDF, which needs Chrome")
        args = parser.parse_args(rest)
        renderer = None if args.no_pdf else Chrome(paper_mm=(420, 297))
        print(write_option_sheets(args.study, args.option, args.revision, renderer))
        return 0

    raise DrawingError(f"Unknown dev command: {cmd}")

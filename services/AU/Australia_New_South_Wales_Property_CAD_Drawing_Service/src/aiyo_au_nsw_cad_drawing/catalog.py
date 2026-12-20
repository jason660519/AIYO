"""Offline HTTP server and controller helpers for the aiyo-draw Web Sheet Catalog."""

from __future__ import annotations

import io
import json
import re
import threading
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, unquote, urlparse

from aiyo_all_countries_shared.drawing import REGISTRY, DrawingError, SheetContext

from .case_text import fill_for
from .cli_dev import _context_from_study, sample_context
from .full79 import PLUGIN_PACKAGE
from .model import BuildingModel
from .naming import option_label, sheet_filename
from .options import PREFIX, discover_options, has_3d, label, option_context, read_option, sheet_register
from .model3d import build_model3d_payload, load_site_model, resolve_study_assets
from .register79 import SHEET_META, sheet_slug

_RENDER_LOCK = threading.Lock()

CATEGORY_ORDER = (
    "Admin & Index",
    "Site & Context",
    "Plans & Parking",
    "Elevations",
    "Sections",
    "Unit Types",
    "Details & Finishes",
    "Compliance & Solar",
    "3D & Schedules",
    "Civil & Services",
    "Other",
)


def _sheet_category(sheet_id: str) -> str:
    match = re.fullmatch(r"([A-Z])-(\d{3})", sheet_id)
    if not match or match.group(1) != "A":
        return "Other"
    num = int(match.group(2))
    if num < 40:
        return "Admin & Index"
    if num < 100:
        return "Site & Context"
    if num < 200:
        return "Plans & Parking"
    if num < 300:
        return "Elevations"
    if num < 400:
        return "Sections"
    if num < 500:
        return "Unit Types"
    if num < 700:
        return "Details & Finishes"
    if num < 800:
        return "Compliance & Solar"
    if num < 900:
        return "3D & Schedules"
    return "Civil & Services"


def _sheet_filename(sheet_id: str, title_en: str, rev: str, profile: dict) -> tuple[str, str]:
    slug = (
        sheet_slug(sheet_id, profile)
        if sheet_id in SHEET_META
        else re.sub(r"[^A-Za-z0-9]+", "_", title_en).strip("_")[:52] or "Sheet"
    )
    return slug, sheet_filename(profile, profile.get("option_code", ""), sheet_id, slug, rev)


def generic_g5_context(rev: str = "R00") -> SheetContext:
    """Build a generic case-agnostic G+5 fixture on a 20 x 40 m lot."""
    mix = [[]] + [[["2BR", 80], ["3BR", 105]]] * 5
    levels = [
        {
            "id": "G" if not i else f"L{i}",
            "height_m": 3.4 if i == 0 else 3.1,
            "elevation_m": 0.0 if i == 0 else 3.4 + (i - 1) * 3.1,
            "rear_setback_m": 7.0,
            "dwellings": units,
        }
        for i, units in enumerate(mix)
    ]
    model = BuildingModel(
        {
            "study_id": "GENERIC_G5",
            "length_unit": "m",
            "revision": rev,
            "site": {
                "area_m2": 800.0,
                "vertices": [
                    [0.0, 0.0],
                    [20.0, 0.0],
                    [20.0, 40.0],
                    [0.0, 40.0],
                ],
            },
            "design": {
                "x": 3.0,
                "y": 9.0,
                "width": 14.0,
                "core": [3.0, 9.0, 8.0, 5.4],
                "levels": levels,
            },
        },
        {
            "address": "Generic G+5 Test Site (20 x 40 m)",
            "option_code": "DEMO-G5",
            "option_title": "Generic apartment G+5",
            "street": "Sample Avenue",
            "locality": "Sydney NSW 2000",
            "lot": "Lot 1 DP 999999",
            "east": "2",
            "west": "4",
            "rear": "Rear Lane",
            "historical": [],
            "preview_top": 19.9,
        },
    )
    return SheetContext(
        model=model,
        revision=rev,
        ev={"slots": []},
        facade_dir=None,
    )


def _fixture_summary(label: str, ctx: SheetContext) -> dict:
    m = ctx.model
    profile = m.profile or {}
    return {
        "label": label,
        "summary": {
            "address": str(profile.get("address", "")),
            "site_area_m2": round(float(m.area), 1),
            "footprint": f"{m.w:.1f} x {m.depth:.1f} m",
            "levels": len(m.levels),
            "units": int(m.unit_count),
            "height_m": round(float(m.top), 2),
        },
    }


def get_fixture_context(
    fixture_id: str,
    rev: str = "R00",
    study: Path | None = None,
) -> SheetContext:
    """Resolve a named fixture ID to a SheetContext."""
    if fixture_id == "sample_g9":
        return sample_context(rev)
    if fixture_id == "generic_g5":
        return generic_g5_context(rev)
    if fixture_id == "study" and study is not None:
        return _context_from_study(study, rev)
    if fixture_id.startswith(PREFIX) and study is not None:
        return option_context(study, fixture_id, rev)
    raise KeyError(f"Unknown fixture '{fixture_id}'")


def _ensure_discovered() -> None:
    REGISTRY.discover(PLUGIN_PACKAGE)


def _demo(fixture_id: str, ctx: SheetContext, count: int) -> dict:
    p = ctx.model.profile
    name = option_label(p, p["option_code"], p["option_title"])
    return {"id": fixture_id, "group": "Demo", "sheet_count": count, "has_3d": True, **_fixture_summary(name, ctx)}


def _case_fixtures(study: Path, rev: str, count: int) -> list[dict]:
    """The study's options, G+9 first. An option without drawings or a model is still listed, and says so."""
    options = discover_options(study)
    rows = []
    if "study" not in options:
        ctx = _context_from_study(study, rev)
        rows.append({"id": "study", "group": "Case options", "sheet_count": count, "has_3d": True,
                     **_fixture_summary(option_label(ctx.model.profile, "", study.name), ctx)})
    for fixture_id in sorted(options, key=lambda i: (i != "study", i)):
        path, option = read_option(study, fixture_id)
        name = label(study, option)
        row = {"id": fixture_id, "group": "Case options", "label": name, "summary": None}
        if fixture_id == "study":
            row |= {"sheet_count": count, "has_3d": True, **_fixture_summary(name, _context_from_study(study, rev))}
        else:
            drawn = sheet_register(path)
            row |= {"sheet_count": len(drawn[1]["sheets"]) if drawn else 0, "has_3d": has_3d(path, option)}
            if row["has_3d"]:
                row |= _fixture_summary(name, option_context(study, fixture_id, rev))
        rows.append(row)
    return rows


def _option_sheets(study: Path, fixture_id: str) -> tuple[list[dict], str, str]:
    path, _ = read_option(study, fixture_id)
    drawn = sheet_register(path)
    if drawn is None:
        return [], "", ""
    register = drawn[1]
    rows = [
        {
            "sheet_id": s["sheet_id"],
            "discipline": "arch",
            "jurisdiction": "au-nsw",
            "scale": s["scale"],
            "scale_label": f"1:{s['scale']}" if s["scale"] else "NTS",
            "title_en": s["title_en"],
            "category": s["category"],
            "regulations": [],
            "author": "",
            "slug": Path(s["file"]).stem,
            "filename": Path(s["file"]).name,
        }
        for s in register["sheets"]
    ]
    return rows, register["revision"], register["paper"]


def build_catalog_payload(rev: str = "R00", study: Path | None = None, fixture_id: str | None = None) -> dict:
    """Return the fixtures and the sheets of one of them. An option lists only its own drawings."""
    with _RENDER_LOCK:
        _ensure_discovered()
        plugins = REGISTRY.list_plugins()

    demos = [_demo("sample_g9", sample_context(rev), len(plugins)), _demo("generic_g5", generic_g5_context(rev), len(plugins))]
    fixtures = (_case_fixtures(study, rev, len(plugins)) if study is not None else []) + demos
    fixture_id = fixture_id or fixtures[0]["id"]
    if fixture_id not in {f["id"] for f in fixtures}:
        raise KeyError(f"Unknown fixture '{fixture_id}'")
    if fixture_id.startswith(PREFIX):
        rows, drawn_rev, paper = _option_sheets(study, fixture_id)
        present = {r["category"] for r in rows}
        return {
            "fixture": fixture_id,
            "count": len(rows),
            "revision": drawn_rev,
            "paper": paper,
            "has_3d": True,
            "fixtures": fixtures,
            "categories": [c for c in CATEGORY_ORDER if c in present],
            "sheets": rows,
        }
    profile = get_fixture_context(fixture_id, rev=rev, study=study).model.profile or {}

    sheets = []
    present_cats: set[str] = set()
    for p in plugins:
        meta = p.meta
        cat = _sheet_category(meta.sheet_id)
        present_cats.add(cat)
        slug, filename = _sheet_filename(meta.sheet_id, fill_for(profile, meta.title_en), rev, profile)
        sheets.append(
            {
                "sheet_id": meta.sheet_id,
                "discipline": meta.discipline,
                "jurisdiction": meta.jurisdiction,
                "scale": meta.scale,
                "scale_label": f"1:{meta.scale}" if meta.scale else "NTS",
                "title_en": fill_for(profile, meta.title_en),
                "category": cat,
                "regulations": [fill_for(profile, r) for r in meta.regulations],
                "author": meta.author,
                "slug": slug,
                "filename": filename,
            }
        )

    categories = [cat for cat in CATEGORY_ORDER if cat in present_cats]
    return {
        "fixture": fixture_id,
        "count": len(sheets),
        "revision": rev,
        "paper": "A1 landscape (841 × 594 mm)",
        "has_3d": True,
        "fixtures": fixtures,
        "categories": categories,
        "sheets": sheets,
    }


def render_sheet_svg(
    sheet_id: str,
    fixture_id: str = "sample_g9",
    rev: str = "R00",
    study: Path | None = None,
) -> tuple[str, str]:
    """Render one registered sheet to SVG text and return ``(svg_text, filename)``."""
    if fixture_id.startswith(PREFIX):
        drawn = sheet_register(read_option(study, fixture_id)[0]) if study is not None else None
        row = next((s for s in drawn[1]["sheets"] if s["sheet_id"] == sheet_id), None) if drawn else None
        if row is None:
            raise KeyError(f"No drawing {sheet_id} for '{fixture_id}'")
        path = (drawn[0] / row["file"]).resolve()
        if not path.is_relative_to(drawn[0].resolve()):
            raise KeyError(f"Invalid drawing path for {sheet_id}")
        return path.read_text(encoding="utf-8"), path.name
    ctx = get_fixture_context(fixture_id, rev=rev, study=study)
    with _RENDER_LOCK:
        _ensure_discovered()
        try:
            plugin = REGISTRY.get(sheet_id)
        except DrawingError as exc:
            raise KeyError(str(exc)) from exc
        page = plugin.render(ctx)
        _, filename = _sheet_filename(plugin.meta.sheet_id, fill_for(ctx.model.profile, plugin.meta.title_en), rev, ctx.model.profile or {})
        with TemporaryDirectory() as tmp:
            svg_path = Path(tmp) / filename
            page.save(svg_path)
            svg_text = svg_path.read_text(encoding="utf-8")
    return svg_text, filename


def build_bundle_zip(
    sheet_ids: list[str],
    fixture_id: str = "sample_g9",
    rev: str = "R00",
    study: Path | None = None,
) -> bytes:
    """Render selected sheets and return an in-memory ZIP bundle."""
    cleaned = [sid.strip() for sid in sheet_ids if sid.strip()]
    if not cleaned:
        raise ValueError("Select at least one sheet ID to export.")

    catalog = build_catalog_payload(rev, study, fixture_id)
    titles = {s["sheet_id"]: s for s in catalog["sheets"]}
    name = next(f["label"] for f in catalog["fixtures"] if f["id"] == fixture_id)
    register_entries = []
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for sid in cleaned:
            svg_text, filename = render_sheet_svg(sid, fixture_id=fixture_id, rev=rev, study=study)
            zf.writestr(filename, svg_text.encode("utf-8"))
            register_entries.append(
                {"sheet_id": sid, "title_en": titles[sid]["title_en"], "scale": titles[sid]["scale"], "filename": filename}
            )
        zf.writestr(
            "sheet_register.json",
            json.dumps(
                {
                    "fixture": fixture_id,
                    "revision": catalog["revision"],
                    "status": "CONCEPT REVIEW",
                    "option": name,
                    "count": len(register_entries),
                    "sheets": register_entries,
                },
                indent=2,
                ensure_ascii=False,
            ).encode("utf-8"),
        )
    return buf.getvalue()


def find_static_dir() -> Path:
    """Locate apps/sheet_catalog/public relative to the monorepo root."""
    repo_root = Path(__file__).resolve().parents[5]
    return repo_root / "apps" / "sheet_catalog" / "public"


def create_server(
    host: str = "127.0.0.1",
    port: int = 8765,
    rev: str = "R00",
    study: Path | None = None,
    static_dir: Path | None = None,
) -> ThreadingHTTPServer:
    """Create the local HTTP server serving the Web Sheet Catalog UI and API."""
    public_dir = (static_dir or find_static_dir()).resolve()
    three_root = (public_dir.parent / "node_modules" / "three").resolve()
    static_routes = {
        "/": ("index.html", "text/html; charset=utf-8"),
        "/index.html": ("index.html", "text/html; charset=utf-8"),
        "/styles.css": ("styles.css", "text/css; charset=utf-8"),
        "/app.js": ("app.js", "application/javascript; charset=utf-8"),
        "/3d": ("viewer3d.html", "text/html; charset=utf-8"),
        "/3d/": ("viewer3d.html", "text/html; charset=utf-8"),
        "/viewer3d.html": ("viewer3d.html", "text/html; charset=utf-8"),
        "/viewer3d.css": ("viewer3d.css", "text/css; charset=utf-8"),
        "/parking.js": ("parking.js", "application/javascript; charset=utf-8"),
        "/ground_parking.js": ("ground_parking.js", "application/javascript; charset=utf-8"),
        "/viewer3d.js": ("viewer3d.js", "application/javascript; charset=utf-8"),
        "/existing_site.js": ("existing_site.js", "application/javascript; charset=utf-8"),
        "/3d/film": ("film.html", "text/html; charset=utf-8"),
        "/film.js": ("film.js", "application/javascript; charset=utf-8"),
        "/3d/pipeline": ("pipeline.html", "text/html; charset=utf-8"),
        "/pipeline.html": ("pipeline.html", "text/html; charset=utf-8"),
    }

    class CatalogHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args) -> None:  # noqa: A002
            return

        def _send_bytes(
            self,
            body: bytes,
            content_type: str,
            status: int = 200,
            extra_headers: dict[str, str] | None = None,
        ) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            if extra_headers:
                for key, value in extra_headers.items():
                    self.send_header(key, value)
            self.end_headers()
            self.wfile.write(body)

        def _send_json(self, payload: dict, status: int = 200) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self._send_bytes(body, "application/json; charset=utf-8", status=status)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            path = parsed.path
            query = parse_qs(parsed.query)

            if path in static_routes:
                filename, content_type = static_routes[path]
                file_path = public_dir / filename
                if not file_path.is_file():
                    self._send_json({"error": f"Missing static asset: {filename}"}, status=500)
                    return
                self._send_bytes(file_path.read_bytes(), content_type)
                return

            if path == "/api/health":
                with _RENDER_LOCK:
                    _ensure_discovered()
                    count = len(REGISTRY.list_plugins())
                self._send_json({"ok": True, "sheets": count, "has_3d": True})
                return

            if path == "/api/sheets":
                try:
                    payload = build_catalog_payload(rev, study, query.get("fixture", [None])[0])
                except KeyError as exc:
                    self._send_json({"error": str(exc)}, status=404)
                    return
                self._send_json(payload)
                return

            if path == "/api/model3d":
                default_fx = "study" if study is not None else "sample_g9"
                fixture_id = query.get("fixture", [default_fx])[0]
                try:
                    payload = build_model3d_payload(fixture_id=fixture_id, rev=rev, study=study)
                except KeyError as exc:
                    self._send_json({"error": str(exc)}, status=400)
                    return
                self._send_json(payload)
                return

            if path.startswith("/vendor/three/"):
                rel = unquote(path.removeprefix("/vendor/three/"))
                target = (three_root / rel).resolve()
                if not target.is_relative_to(three_root) or not target.is_file():
                    self._send_json({"error": "Vendor asset not found"}, status=404)
                    return
                if target.suffix == ".js":
                    ctype = "application/javascript; charset=utf-8"
                elif target.suffix == ".wasm":
                    ctype = "application/wasm"
                else:
                    ctype = "application/octet-stream"
                self._send_bytes(target.read_bytes(), ctype)
                return

            if path == "/api/site-model":
                sm = load_site_model(study)
                if not sm:
                    self._send_json({"error": "No existing_site_model.json; run aiyo-site-model build"}, status=404)
                    return
                self._send_json(sm)
                return

            if path == "/api/assets/ortho.jpg":
                tile = resolve_study_assets(study).get("ortho_tile")
                if tile is None:
                    self._send_json({"error": "Orthophoto tile not built"}, status=404)
                    return
                self._send_bytes(tile.read_bytes(), "image/jpeg")
                return

            if path in ("/api/assets/webodm.glb", "/api/assets/sculta.glb"):
                key = "webodm_glb" if path.endswith("webodm.glb") else "sculta_glb"
                study_assets = resolve_study_assets(study)
                asset_path = study_assets.get(key)
                if asset_path is None or not asset_path.is_file():
                    self._send_json({"error": f"Asset {key} not available for this server"}, status=404)
                    return
                size = asset_path.stat().st_size
                self.send_response(200)
                self.send_header("Content-Type", "model/gltf-binary")
                self.send_header("Content-Length", str(size))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                with asset_path.open("rb") as fh:
                    while chunk := fh.read(1024 * 256):
                        self.wfile.write(chunk)
                return

            if path.startswith("/api/sheets/") and path.endswith(".svg"):
                sheet_id = unquote(path.removeprefix("/api/sheets/").removesuffix(".svg")).strip()
                fixture_id = query.get("fixture", ["sample_g9"])[0]
                if not fixture_id.startswith(PREFIX):
                    try:
                        get_fixture_context(fixture_id, rev=rev, study=study)
                    except KeyError as exc:
                        self._send_json({"error": str(exc)}, status=400)
                        return
                try:
                    svg_text, filename = render_sheet_svg(
                        sheet_id, fixture_id=fixture_id, rev=rev, study=study
                    )
                except KeyError as exc:
                    self._send_json({"error": str(exc)}, status=404)
                    return
                self._send_bytes(
                    svg_text.encode("utf-8"),
                    "image/svg+xml; charset=utf-8",
                    extra_headers={"Content-Disposition": f'inline; filename="{filename}"'},
                )
                return

            if path == "/api/export/bundle":
                raw_sheets = query.get("sheets", [""])[0]
                fixture_id = query.get("fixture", ["sample_g9"])[0]
                sheet_ids = [s.strip() for s in raw_sheets.split(",") if s.strip()]
                try:
                    bundle = build_bundle_zip(sheet_ids, fixture_id=fixture_id, rev=rev, study=study)
                except (ValueError, KeyError) as exc:
                    self._send_json({"error": str(exc)}, status=400)
                    return
                zip_name = f"aiyo_draw_{fixture_id}_{len(sheet_ids)}sheets_{rev}.zip"
                self._send_bytes(
                    bundle,
                    "application/zip",
                    extra_headers={"Content-Disposition": f'attachment; filename="{zip_name}"'},
                )
                return

            self._send_json({"error": "Not found"}, status=404)

    return ThreadingHTTPServer((host, port), CatalogHandler)


def serve_catalog(
    host: str = "127.0.0.1",
    port: int = 8765,
    rev: str = "R00",
    study: Path | None = None,
) -> None:
    """Start the Web Sheet Catalog server and block until interrupted."""
    server = create_server(host=host, port=port, rev=rev, study=study)
    bound_host, bound_port = server.server_address[:2]
    print(f"aiyo-draw Sheet Catalog running at http://{bound_host}:{bound_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

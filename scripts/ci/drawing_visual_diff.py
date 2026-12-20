"""Generate SVG structural/visual diff reports for aiyo-draw sheet plugins.

Usage:
    uv run python scripts/ci/drawing_visual_diff.py --out _build/visual_diff
    uv run python scripts/ci/drawing_visual_diff.py --base-ref origin/main --out _build/visual_diff
    uv run python scripts/ci/drawing_visual_diff.py --sheets A-040,A-151,A-301 --out _build/visual_diff
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from hashlib import sha256
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

from aiyo_all_countries_shared.drawing import REGISTRY
from aiyo_au_nsw_cad_drawing.case_text import fill_for
from aiyo_au_nsw_cad_drawing.catalog import get_fixture_context, render_sheet_svg
from aiyo_au_nsw_cad_drawing.full79 import PLUGIN_PACKAGE

REPO_ROOT = Path(__file__).resolve().parents[2]
CORE_SMOKE_SHEETS = (
    "A-000",
    "A-040",
    "A-100",
    "A-102",
    "A-103",
    "A-151",
    "A-201",
    "A-301",
    "A-404",
    "A-712",
)
DEFAULT_SMOKE_SHEETS = ("A-040", "A-151", "A-301")
SHARED_PATH_MARKERS = (
    "components/",
    "model.py",
    "register79.py",
    "full79.py",
    "plugins.py",
    "catalog.py",
    "case_text.py",
    "samples/",
)
SHEET_ID_RE = re.compile(r'sheet_id\s*=\s*["\']([A-Z]-[0-9]{3})["\']')


def _changed_files(base_ref: str) -> list[str]:
    proc = subprocess.run(
        ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return []
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def resolve_target_sheets(sheets_arg: str | None, base_ref: str | None) -> list[str]:
    """Determine which sheet IDs to render and diff."""
    REGISTRY.discover(PLUGIN_PACKAGE)
    registered_ids = [p.meta.sheet_id for p in REGISTRY.list_plugins()]
    registered_set = set(registered_ids)

    if sheets_arg:
        if sheets_arg.strip().upper() == "ALL":
            return registered_ids
        requested = [s.strip() for s in sheets_arg.split(",") if s.strip()]
        return [sid for sid in requested if sid in registered_set] or requested

    if base_ref:
        changed = _changed_files(base_ref)
        selected: set[str] = set()
        touch_shared = False
        for rel in changed:
            if any(marker in rel for marker in SHARED_PATH_MARKERS):
                touch_shared = True
            if "/sheets/" in rel and rel.endswith(".py"):
                full_path = REPO_ROOT / rel
                if full_path.is_file():
                    text = full_path.read_text(encoding="utf-8", errors="ignore")
                    match = SHEET_ID_RE.search(text)
                    if match and match.group(1) in registered_set:
                        selected.add(match.group(1))
        if touch_shared:
            selected.update(s for s in CORE_SMOKE_SHEETS if s in registered_set)
        if selected:
            return sorted(selected)

    return [s for s in DEFAULT_SMOKE_SHEETS if s in registered_set]


def _validate_svg(svg_text: str) -> dict:
    """Validate SVG XML, viewBox, and CONCEPT REVIEW stamp."""
    valid_xml = True
    error = None
    viewbox = None
    element_count = 0
    try:
        root = ET.fromstring(svg_text)
        viewbox = root.attrib.get("viewBox")
        element_count = sum(1 for _ in root.iter())
    except ET.ParseError as exc:
        valid_xml = False
        error = str(exc)

    has_viewbox = viewbox == "0 0 841 594"
    has_concept_stamp = "CONCEPT REVIEW" in svg_text
    return {
        "xml_valid": valid_xml,
        "xml_error": error,
        "viewbox": viewbox,
        "viewbox_ok": has_viewbox,
        "concept_stamp_ok": has_concept_stamp,
        "element_count": element_count,
        "bytes": len(svg_text.encode("utf-8")),
        "sha256": sha256(svg_text.encode("utf-8")).hexdigest(),
    }


def _render_base_sheets(
    base_ref: str,
    sheet_ids: list[str],
    fixture: str,
    rev: str,
) -> dict[str, str]:
    """Render target sheets from base_ref inside a detached temporary git worktree."""
    base_svgs: dict[str, str] = {}
    with TemporaryDirectory() as tmp:
        wt_dir = Path(tmp) / "base_wt"
        add_proc = subprocess.run(
            ["git", "worktree", "add", "--detach", str(wt_dir), base_ref],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if add_proc.returncode != 0:
            return base_svgs
        try:
            src_paths = [
                wt_dir / "packages/All_Countries_Shared/src",
                wt_dir / "packages/Australia_Shared/src",
                wt_dir / "packages/Australia_New_South_Wales_Shared/src",
                wt_dir / "services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/src",
            ]
            if not all(p.is_dir() for p in src_paths):
                return base_svgs

            env = os.environ.copy()
            env["PYTHONPATH"] = os.pathsep.join(str(p) for p in src_paths)
            helper_code = (
                "import json, sys\n"
                "from pathlib import Path\n"
                "from aiyo_au_nsw_cad_drawing.catalog import render_sheet_svg\n"
                "out_dir = Path(sys.argv[1])\n"
                "fixture = sys.argv[2]\n"
                "rev = sys.argv[3]\n"
                "ids = json.loads(sys.argv[4])\n"
                "ok = {}\n"
                "for sid in ids:\n"
                "    try:\n"
                "        svg, fname = render_sheet_svg(sid, fixture_id=fixture, rev=rev)\n"
                "        (out_dir / fname).write_text(svg, encoding='utf-8')\n"
                "        ok[sid] = fname\n"
                "    except Exception:\n"
                "        pass\n"
                "print(json.dumps(ok))\n"
            )
            out_base = Path(tmp) / "svgs"
            out_base.mkdir()
            run_proc = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    helper_code,
                    str(out_base),
                    fixture,
                    rev,
                    json.dumps(sheet_ids),
                ],
                cwd=wt_dir,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            if run_proc.returncode == 0 and run_proc.stdout.strip():
                mapping = json.loads(run_proc.stdout.strip().splitlines()[-1])
                for sid, fname in mapping.items():
                    fpath = out_base / fname
                    if fpath.is_file():
                        base_svgs[sid] = fpath.read_text(encoding="utf-8")
        finally:
            subprocess.run(
                ["git", "worktree", "remove", "--force", str(wt_dir)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
    return base_svgs


def _diff_counts(base_text: str, head_text: str) -> tuple[int, int]:
    added = 0
    removed = 0
    for line in difflib.unified_diff(
        base_text.splitlines(),
        head_text.splitlines(),
        lineterm="",
    ):
        if line.startswith("+") and not line.startswith("+++"):
            added += 1
        elif line.startswith("-") and not line.startswith("---"):
            removed += 1
    return added, removed


def _render_markdown(results: list[dict], base_ref: str | None, fixture: str) -> str:
    total = len(results)
    errors = sum(1 for r in results if not (r["xml_valid"] and r["viewbox_ok"]))
    changed = sum(1 for r in results if r["status"] == "CHANGED")
    new_count = sum(1 for r in results if r["status"] == "NEW")
    lines = [
        "## `aiyo-draw` Visual Diff Summary",
        "",
        f"- **Fixture**: `{fixture}`",
        f"- **Base ref**: `{base_ref or 'none (single-snapshot check)'}`",
        f"- **Sheets checked**: {total} (changed: {changed}, new/no-base: {new_count}, errors: {errors})",
        "",
        "| Sheet | Scale | Status | XML | ViewBox | Elements | Diff (+/−) | SHA-256 |",
        "| --- | --- | --- | --- | --- | ---: | --- | --- |",
    ]
    for r in results:
        scale_txt = f"1:{r['scale']}" if r["scale"] else "NTS"
        xml_txt = "PASS" if r["xml_valid"] else "FAIL"
        vb_txt = "OK" if r["viewbox_ok"] else f"BAD ({r['viewbox']})"
        diff_txt = f"+{r['added_lines']} / -{r['removed_lines']}" if r["has_base"] else "—"
        lines.append(
            f"| `{r['sheet_id']}` | {scale_txt} | **{r['status']}** | {xml_txt} | {vb_txt} | "
            f"{r['element_count']} | {diff_txt} | `{r['sha256'][:10]}` |"
        )
    lines.append("")
    return "\n".join(lines)


def _render_html(
    results: list[dict],
    head_svgs: dict[str, str],
    base_svgs: dict[str, str],
    base_ref: str | None,
    fixture: str,
) -> str:
    cards: list[str] = []
    for r in results:
        sid = r["sheet_id"]
        status = r["status"]
        badge_cls = status.lower()
        head_svg = head_svgs.get(sid, "")
        base_svg = base_svgs.get(sid)
        if base_svg is not None:
            panes = (
                f"<div class='pane'><div class='pane-label'>BASE ({escape(base_ref or '')})</div>{base_svg}</div>"
                f"<div class='pane'><div class='pane-label'>HEAD</div>{head_svg}</div>"
            )
            grid_cls = "grid two"
        else:
            panes = f"<div class='pane'><div class='pane-label'>HEAD</div>{head_svg}</div>"
            grid_cls = "grid one"
        cards.append(
            "<article class='card'>"
            "<div class='card-head'>"
            f"<div><strong>{escape(sid)}</strong> — {escape(r['title_en'])} "
            f"<span class='zh'>{escape(r['title_zh'])}</span></div>"
            f"<div class='badges'><span class='badge {badge_cls}'>{escape(status)}</span>"
            f"<span class='meta'>{r['element_count']} els · {r['sha256'][:10]}</span></div>"
            "</div>"
            f"<div class='{grid_cls}'>{panes}</div>"
            "</article>"
        )
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<title>aiyo-draw Visual Diff Report</title>"
        "<style>"
        "body{margin:0;background:#101b21;color:#e6f0f3;font-family:Arial,sans-serif;padding:24px}"
        "header{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;border-bottom:1px solid #243843;padding-bottom:12px}"
        "h1{margin:0;font-size:20px}"
        ".sub{color:#93aab4;font-size:13px}"
        ".card{background:#17252d;border:1px solid #243843;border-radius:8px;margin-bottom:20px;overflow:hidden}"
        ".card-head{display:flex;justify-content:space-between;align-items:center;padding:10px 16px;background:#0d161b;font-size:14px}"
        ".zh{color:#93aab4;font-size:12px;margin-left:6px}"
        ".badges{display:flex;align-items:center;gap:10px}"
        ".badge{font-size:11px;font-weight:700;padding:2px 8px;border-radius:999px}"
        ".badge.unchanged{background:#1f333d;color:#93aab4}"
        ".badge.changed{background:#0f766e;color:#fff}"
        ".badge.new{background:#b44926;color:#fff}"
        ".meta{font-family:monospace;font-size:11px;color:#93aab4}"
        ".grid{display:grid;gap:12px;padding:12px;background:#dce3e8}"
        ".grid.two{grid-template-columns:1fr 1fr}"
        ".grid.one{grid-template-columns:1fr}"
        ".pane{background:#fff;border:1px solid #9eb0b8}"
        ".pane-label{background:#142f39;color:#fff;font-size:11px;font-weight:700;padding:4px 8px}"
        ".pane svg{display:block;width:100%;height:auto}"
        "</style></head><body>"
        f"<header><h1>aiyo-draw Visual Diff Report</h1>"
        f"<div class='sub'>Fixture: {escape(fixture)} · Base: {escape(base_ref or 'none')} · {len(results)} sheet(s)</div></header>"
        + "".join(cards)
        + "</body></html>"
    )


def run_visual_diff(
    out_dir: Path,
    sheets_arg: str | None = None,
    base_ref: str | None = None,
    fixture: str = "sample_g9",
    rev: str = "R00",
) -> int:
    """Execute visual diff generation and return process exit code."""
    target_ids = resolve_target_sheets(sheets_arg, base_ref)
    if not target_ids:
        print("No target sheets resolved.", file=sys.stderr)
        return 1

    REGISTRY.discover(PLUGIN_PACKAGE)
    head_dir = out_dir / "svg_head"
    base_dir = out_dir / "svg_base"
    head_dir.mkdir(parents=True, exist_ok=True)
    if base_ref:
        base_dir.mkdir(parents=True, exist_ok=True)

    base_svgs = _render_base_sheets(base_ref, target_ids, fixture, rev) if base_ref else {}
    head_svgs: dict[str, str] = {}
    profile = get_fixture_context(fixture, rev=rev).model.profile
    results: list[dict] = []
    errors = 0

    for sid in target_ids:
        plugin = REGISTRY.get(sid)
        svg_text, filename = render_sheet_svg(sid, fixture_id=fixture, rev=rev)
        (head_dir / filename).write_text(svg_text, encoding="utf-8")
        head_svgs[sid] = svg_text

        metrics = _validate_svg(svg_text)
        if not (metrics["xml_valid"] and metrics["viewbox_ok"]):
            errors += 1

        base_text = base_svgs.get(sid)
        if base_text is not None:
            (base_dir / filename).write_text(base_text, encoding="utf-8")
            if base_text == svg_text:
                status = "UNCHANGED"
                added, removed = 0, 0
            else:
                status = "CHANGED"
                added, removed = _diff_counts(base_text, svg_text)
        else:
            status = "NEW"
            added, removed = 0, 0

        results.append(
            {
                "sheet_id": sid,
                "title_en": fill_for(profile, plugin.meta.title_en),
                "title_zh": fill_for(profile, plugin.meta.title_zh),
                "scale": plugin.meta.scale,
                "filename": filename,
                "status": status,
                "has_base": base_text is not None,
                "added_lines": added,
                "removed_lines": removed,
                **metrics,
            }
        )

    summary_payload = {
        "fixture": fixture,
        "revision": rev,
        "base_ref": base_ref,
        "total": len(results),
        "errors": errors,
        "sheets": results,
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary_payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (out_dir / "pr_summary.md").write_text(
        _render_markdown(results, base_ref, fixture),
        encoding="utf-8",
    )
    (out_dir / "visual_diff_report.html").write_text(
        _render_html(results, head_svgs, base_svgs, base_ref, fixture),
        encoding="utf-8",
    )
    print(f"Wrote visual diff report to {out_dir / 'visual_diff_report.html'} ({len(results)} sheets, {errors} errors)")
    return 1 if errors else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate aiyo-draw SVG visual diff reports.")
    parser.add_argument("--out", type=Path, default=Path("_build/visual_diff"))
    parser.add_argument("--base-ref", default=None)
    parser.add_argument("--sheets", default=None, help="Comma-separated sheet IDs or ALL")
    parser.add_argument("--fixture", default="sample_g9")
    parser.add_argument("--revision", default="R00")
    args = parser.parse_args()
    return run_visual_diff(
        out_dir=args.out,
        sheets_arg=args.sheets,
        base_ref=args.base_ref,
        fixture=args.fixture,
        rev=args.revision,
    )


if __name__ == "__main__":
    raise SystemExit(main())

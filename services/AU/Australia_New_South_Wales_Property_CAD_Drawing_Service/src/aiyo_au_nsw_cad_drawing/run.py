import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import asdict
from datetime import datetime
from hashlib import sha256
from importlib.resources import files
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

from aiyo_all_countries_shared.drawing import (
    DrawingError,
    DrawingRenderer,
    DrawingReviewer,
    PDFPublisher,
)
from aiyo_all_countries_shared.massing_3d.verify import verify_glb
from aiyo_au_nsw_shared.functions.open_pdf_studio import Chrome, Studio
from jsonschema import validate

from .case_text import SITE_CONTEXT, load_profile
from .check import PDFCheck, bind, check_dimensions, check_refs
from .exchange import dxf
from .full79 import build_full79
from .model import Stack
from .naming import drawing_stem, sheet_filename
from .register79 import sheet_slug
from .sheets import build


G9_CODE = "APT-G9-B1"  # the 79-sheet register is drawn for this scheme only


def _study_prefix(profile: dict) -> str:
    """Address and option fields that open every 79-sheet file name."""
    return drawing_stem(profile, profile.get("option_code") or G9_CODE)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def issue_blocks(report, source):
    blocks = list(report["holds"])
    if digest(source) != report["register"]["input_sha256"]:
        blocks.append("Stale inputs")
    if not report.get("owner_go"):
        blocks.append("G4 missing")
    if not report.get("reviewer"):
        blocks.append("Named review missing")
    return blocks


def draw(
    study,
    rev,
    renderer: DrawingRenderer,
    publisher: PDFPublisher,
    reviewer: DrawingReviewer,
    register_size: int = 15,
):
    if not re.fullmatch("R[0-9]{2}", rev):
        raise DrawingError("Use Rnn")
    cad = study.resolve() / "CADs"
    source = cad / "Parameters/design_parameters.json"
    profile_path = cad / "Parameters/drawing_profile.json"
    profile = load_profile(study, json.loads(profile_path.read_text()))
    evidence = [source, profile_path, *(study / name for name in profile["evidence"])]
    if (study / SITE_CONTEXT).is_file():
        evidence.append(study / SITE_CONTEXT)
    preview = cad / "Sculta" / "APT_9S_Sculta_Massing_R01.glb"
    if preview.exists():
        evidence.append(preview)
        profile["preview_top"] = round(
            verify_glb(preview.read_bytes())["bounds_max"][1], 3
        )
    ev_path = cad / "Parameters/APT_G9_EV_R04.json"
    if register_size == 79 and ev_path.exists():
        evidence.append(ev_path)
    hashes = {f.name: digest(f) for f in evidence}
    m = Stack(json.loads(source.read_text()))
    m.profile = profile
    if register_size == 79:
        ev = json.loads(ev_path.read_text()) if ev_path.exists() else {"slots": []}
        pages = build_full79(m, rev, ev, cad / "Review" / "Facade_R02")
    else:
        pages = build(m, rev)
    ids = check_refs(pages)
    views = [p.view for p in pages]
    register = {
        "version": "1.0.0",
        "revision": rev,
        "sheets": list(map(asdict, views)),
        "input_sha256": hashes[source.name],
    }
    validate(
        register,
        json.loads(
            files("aiyo_all_countries_shared.drawing")
            .joinpath("schemas", "register.v1.json")
            .read_text()
        ),
    )
    out = cad / "Drawings" / "03_Review" / rev
    prefix = _study_prefix(profile)
    if register_size == 79:
        qa = cad / "QA" / f"QA_Preflight_Report_{prefix}_{rev}.json"
    else:
        qa = cad / "QA" / f"APT_G9_DrawingQA_{rev}.json"
    if out.exists() or qa.exists():
        raise DrawingError("Review revision exists. Select a new revision.")
    qa_candidates = list(qa.parent.glob("APT_G9_DrawingQA_R[0-9][0-9].json")) + list(
        qa.parent.glob("QA_Preflight_Report_*_R[0-9][0-9].json")
    )
    prior_reports = [json.loads(p.read_text()) for p in qa_candidates]
    prior = (
        max(prior_reports, key=lambda r: r["register"]["revision"])
        if prior_reports
        else None
    )
    if prior and prior["register"]["revision"] >= rev:
        raise DrawingError("Use a later revision")
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        bundle = tmp / "bundle"
        svg = bundle / "SVG"
        svg.mkdir(parents=True)
        paths = []
        for p in pages:
            svg_name = (
                sheet_filename(profile, profile.get("option_code") or G9_CODE, p.view.sheet, sheet_slug(p.view.sheet, profile), rev)
                if register_size == 79
                else f"APT_G9_{p.view.sheet}_{rev}.svg"
            )
            paths.append(svg / svg_name)
            p.save(paths[-1])
        dxf_name = (
            f"{prefix}_CAD_Envelope_{rev}.dxf"
            if register_size == 79
            else f"APT_G9_Envelope_{rev}.dxf"
        )
        pdf_name = (
            f"{prefix}_Concept_Drawings_79p_{rev}.pdf"
            if register_size == 79
            else f"APT_G9_Concept_{rev}.pdf"
        )
        dxf(m, bundle / dxf_name, rev=rev, include_b1=(register_size == 79))
        working = tmp / "working.pdf"
        printed = tmp / "studio.pdf"
        final = bundle / pdf_name
        renderer.render(paths, working)
        publication = publisher.publish(working, printed)
        if publication.pages != len(ids) or publication.warnings:
            raise DrawingError("Studio print mismatch or warnings")
        bind(printed, pages, final)
        checker = PDFCheck()
        checker.validate(final, views)
        findings = reviewer.inspect(final)
        measured = {} if register_size == 79 else check_dimensions(final, views)
        gfa_r05 = round(m.gfa - 43.74, 3)
        report = {
            "register": register,
            "created": datetime.now(ZoneInfo("Australia/Sydney")).isoformat(),
            "status": "CONCEPT REVIEW",
            "owner_go": False,
            "reviewer": None,
            "page_size_mm": [841.0, 594.0],
            "bookmarks_count": len(views),
            "internal_links_count": sum(len(p.links) for p in pages),
            "sources": hashes,
            "auxiliary_sculta_sha256": digest(preview) if preview.exists() else None,
            "print": asdict(publication),
            "checks": checker.results,
            "measured_dimension_mm": measured,
            "preview_top": profile.get("preview_top"),
            "preflight": Counter(findings),
            "quantities": {
                "site_area_m2": m.area,
                "gross_plate_m2": round(m.plate, 3),
                "core_area_m2": round(m.core[2] * m.core[3], 3),
                "setback_deduction_l8_m2": 15.66,
                "setback_deduction_l9_m2": 28.08,
                "setback_deduction_total_m2": 43.74,
                "gfa_screen": gfa_r05 if register_size == 79 else m.gfa,
                "fsr_screen": round(gfa_r05 / m.area, 3) if register_size == 79 else m.fsr,
                "fsr_provisional_control": 2.86,
                "roof_top_m": m.top,
                "core_overrun_m": profile.get("preview_top", 32.15),
                "height_provisional_control_m": 28.6,
                "b1_ev_bays_option_a": 18,
                "b1_ev_bays_option_b_recommended": 15,
                "b1_excavation_m2": 445.56,
                "b1_excavation_delta_vs_9bay_m2": 165.06,
                "mix": dict(m.mix),
                "height": m.top,
            },
            "holds": [
                "Survey, AHD datum and true north pending",
                "FSR 3.257 exceeds provisional 2.860 control (+0.397)",
                "Roof 31.15 m (+2.55 m) & core 32.15 m (+3.55 m) exceed provisional 28.60 m control",
                "B1 parking option selection (15 / 18 bay concepts) & 1,200 mm transfer beam soffit check",
                "Core 42.02 m2 dual fire stair & stretcher lift fire engineering (>25 m effective height) sign-off pending",
                "G4 owner go and named reviewer sign-off missing",
            ],
            "artifacts": {
                str(p.relative_to(bundle)): digest(p)
                for p in bundle.rglob("*")
                if p.is_file()
            },
        }
        if prior and "sources" in prior:
            report["previous_revision"] = prior["register"]["revision"]
            report["changed_sources"] = [
                name
                for name, value in hashes.items()
                if prior["sources"].get(name) != value
            ]
        elif prior:
            report["previous_revision"] = prior["register"]["revision"]
        report["blocked_by"] = issue_blocks(report, source)
        if hashes != {f.name: digest(f) for f in evidence}:
            raise DrawingError("Inputs changed while rendering")
        out.parent.mkdir(parents=True, exist_ok=True)
        qa.parent.mkdir(parents=True, exist_ok=True)
        copytree(bundle, out)
        with qa.open("x") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(out / final.name, qa, report["preflight"], sep="\n")


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("list-sheets", "preview", "new-sheet", "serve", "option-sheets"):
        from .cli_dev import run_dev_cli

        raise SystemExit(run_dev_cli(sys.argv[1:]))
    parser = argparse.ArgumentParser()
    parser.add_argument("study", type=Path)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--register", type=int, choices=(15, 79), default=15)
    args = parser.parse_args()
    studio = Studio()
    draw(args.study, args.revision, Chrome(), studio, studio, register_size=args.register)

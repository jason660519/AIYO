"""Development options of a study, read from each `option.json`, as viewer fixtures.

The G+9 scheme keeps the fixture id `study`, because the 79-sheet register is drawn for it.
Every other option is `option:<option_id>`.
"""

import json
from pathlib import Path

from aiyo_all_countries_shared.drawing import DrawingError, SheetContext

from .case_text import load_profile
from .ground_parking import ground_court
from .model import BuildingModel
from .naming import option_label

PREFIX = "option:"
REGISTER_OPTION = "G9_Apartment"
DRAWINGS = "03_Local_CAD_Drawings"
REGISTER = "sheet_register.json"


def _site_profile(study: Path) -> dict:
    intake = study / "01_User_Input" / "intake.json"
    return json.loads(intake.read_text(encoding="utf-8")) if intake.is_file() else {"address": study.name}


def _source(path: Path, option: dict) -> Path | None:
    params = option.get("parameters")
    source = path.parent / params if params else None
    return source if source and source.is_file() else None


def discover_options(study: Path | None) -> dict[str, Path]:
    """Every option.json of the study by fixture id, at any depth under 03_Development_Options."""
    if study is None:
        return {}
    found: dict[str, Path] = {}
    for path in sorted((study.resolve() / "03_Development_Options").rglob("option.json")):
        option_id = json.loads(path.read_text(encoding="utf-8"))["option_id"]
        key = "study" if option_id == REGISTER_OPTION else PREFIX + option_id
        if key in found:
            raise DrawingError(f"Two options share the id {option_id}")
        found[key] = path
    return found


def read_option(study: Path, fixture_id: str) -> tuple[Path, dict]:
    path = discover_options(study).get(fixture_id)
    if path is None:
        raise KeyError(f"Unknown fixture '{fixture_id}'")
    return path, json.loads(path.read_text(encoding="utf-8"))


def label(study: Path, option: dict) -> str:
    return option_label(_site_profile(study), option.get("code", ""), option["title"])


def has_3d(path: Path, option: dict) -> bool:
    """Only layouts with a ground-level court are modelled; the G+9 scheme has its own path."""
    source = _source(path, option)
    return bool(source) and "ground_parking" in json.loads(source.read_text(encoding="utf-8")).get("design", {})


def sheet_register(path: Path) -> tuple[Path, dict] | None:
    """The latest generated drawing set of an option, or None when nothing has been drawn."""
    found = sorted((path.parent / DRAWINGS).glob(f"R[0-9][0-9]/{REGISTER}"))
    return (found[-1].parent, json.loads(found[-1].read_text(encoding="utf-8"))) if found else None


def option_context(study: Path, fixture_id: str, rev: str) -> SheetContext:
    path, option = read_option(study, fixture_id)
    if not has_3d(path, option):
        raise KeyError(f"No 3D model for '{fixture_id}' yet")
    source = _source(path, option)
    model = BuildingModel(json.loads(source.read_text(encoding="utf-8")))
    profile = source.parent / "drawing_profile.json"
    model.profile = load_profile(study, json.loads(profile.read_text(encoding="utf-8")) if profile.is_file() else _site_profile(study))
    site_model = study.resolve() / "02_Site_Intelligence/existing_site_model/existing_site_model.json"
    if site_model.is_file():
        site = json.loads(site_model.read_text(encoding="utf-8"))
        lot = site["local_frame"]["lot_polygon"]
        if len(lot) != len(model.vertices) or any(
            abs(a - b) > 0.05 for p, q in zip(lot, model.vertices) for a, b in zip(p, q)
        ):
            raise DrawingError(f"{option['option_id']}: lot polygon differs from the existing site model")
        model.source["site_frame"] = {"bearing_true_deg": site["frame"]["site_bearing_true_deg"]}
    return SheetContext(model=model, revision=rev, ev={"slots": []}, facade_dir=None)


def option_court(model) -> dict:
    return ground_court(model.source["design"]["ground_parking"])

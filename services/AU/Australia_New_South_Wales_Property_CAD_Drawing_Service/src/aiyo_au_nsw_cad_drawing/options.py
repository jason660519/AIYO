"""Development options of a study, read from each `option.json`, as viewer fixtures `option:<option_id>`."""

import json
from pathlib import Path

from aiyo_all_countries_shared.drawing import DrawingError, SheetContext

from .ground_parking import ground_court
from .model import BuildingModel

PREFIX = "option:"


def discover_options(study: Path | None) -> dict[str, Path]:
    """Options that declare a ground-level vehicle court. Other layouts stay on the `study` fixture."""
    found: dict[str, Path] = {}
    if study is None:
        return found
    for path in sorted((study.resolve() / "03_Development_Options").glob("*/option.json")):
        option = json.loads(path.read_text(encoding="utf-8"))
        params = option.get("parameters")
        source = path.parent / params if params else None
        if source is None or not source.is_file():
            continue
        if "ground_parking" in json.loads(source.read_text(encoding="utf-8")).get("design", {}):
            found[PREFIX + option["option_id"]] = path
    return found


def option_context(study: Path, fixture_id: str, rev: str) -> SheetContext:
    path = discover_options(study).get(fixture_id)
    if path is None:
        raise KeyError(f"Unknown fixture '{fixture_id}'")
    option = json.loads(path.read_text(encoding="utf-8"))
    source = path.parent / option["parameters"]
    model = BuildingModel(json.loads(source.read_text(encoding="utf-8")))
    profile = source.parent / "drawing_profile.json"
    model.profile = json.loads(profile.read_text(encoding="utf-8")) if profile.is_file() else {}
    model.profile["option_title"] = option["title"]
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

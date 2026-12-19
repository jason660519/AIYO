"""Case-agnostic parametric BuildingModel (aliased as Stack for backward compatibility)."""

from collections import Counter
from dataclasses import dataclass
from math import isclose

from aiyo_all_countries_shared.drawing import DrawingError


@dataclass
class Stack:
    source: dict
    profile: dict | None = None

    def __post_init__(self):
        site = self.source["site"]
        d = self.source["design"]
        self.vertices = site["vertices"]
        if len(self.vertices) < 3:
            raise DrawingError("Site polygon requires at least 3 vertices")
        self.area = site["area_m2"]
        if self.area <= 0:
            raise DrawingError("Site area must be positive")
        self.levels = d["levels"]
        if not self.levels:
            raise DrawingError("At least one level is required")
        self.x, self.y, self.w = d["x"], d["y"], d["width"]
        self.core = d["core"]
        if len(self.core) != 4 or self.core[2] <= 0 or self.core[3] <= 0:
            raise DrawingError("Core must be [dx, dy, width, depth] with positive dimensions")
        self.depth = (
            min(y for _, y in self.vertices if y > self.y)
            - self.y
            - self.levels[0]["rear_setback_m"]
        )
        if self.w <= 0 or self.depth <= 0:
            raise DrawingError("Building width and depth must be positive")
        self.mix = Counter()
        z = 0.0
        for i, l in enumerate(self.levels):
            expected_id = "G" if not i else f"L{i}"
            if (
                l["id"] != expected_id
                or not isclose(z, l["elevation_m"], abs_tol=1e-6)
                or l["height_m"] <= 0
                or l["rear_setback_m"] < 0
            ):
                raise DrawingError("Inconsistent stack")
            z += l["height_m"]
            self.mix.update(k for k, _ in l["dwellings"])
        self.top = round(z, 6)
        self.frontage_m = max(vx for vx, _ in self.vertices) - min(vx for vx, _ in self.vertices)
        self.core_area_m2 = self.core[2] * self.core[3]
        self.res_levels = [l for l in self.levels if l["dwellings"]]
        self.unit_count = self.mix.total()
        self.plate = self.w * self.depth
        self.screen = (self.w - 0.4) * (self.depth - 0.4) - self.core_area_m2
        self.gfa = self.screen * len(self.res_levels)
        self.fsr = self.gfa / self.area

    def validate_general(self) -> None:
        """Validate generic geometric invariants for any building stack."""
        if (
            self.area <= 0
            or self.w <= 0
            or self.depth <= 0
            or len(self.levels) < 2
            or self.top <= 0
        ):
            raise DrawingError("Invalid BuildingModel dimensions or level stack")

    def check_template(self):
        # The legacy 15-sheet room sketches and historical context are only registered to this study.
        if (
            self.source["study_id"] != "APT_9S"
            or self.source["revision"] != "R01"
            or self.source["length_unit"] != "m"
            or [self.x, self.y, self.w, round(self.depth, 3), self.area]
            != [3, 5.43, 11.2, 26.718, 655.9]
            or self.core != [1.68, 10.68, 7.84, 5.36]
            or self.top != 31.15
            or len(self.levels) != 10
            or any(l["rear_setback_m"] != 6 for l in self.levels)
            or [l["height_m"] for l in self.levels] != [2.8] + [3.15] * 9
            or [l["dwellings"] for l in self.levels]
            != [[]]
            + [[["1BR", 55], ["2BR", 75]]] * 4
            + [[["2BR", 75], ["3BR", 95]]] * 4
            + [[["2BR", 75], ["2BR", 75]]]
        ):
            raise DrawingError("Re-coordinate case-specific layout before rendering")


BuildingModel = Stack

"""M2 scale and orientation: fit the surveyed lot polygon onto map coordinates."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from aiyo_all_countries_shared.georeference import (
    GeoTransform,
    RigidFit,
    fit_rigid_2d,
    grid_convergence_deg,
    read_geotiff_transform,
    utm_to_wgs84,
)

# Lot frame convention shared with design_parameters.json:
#   x grows from the 60 Union (east) boundary toward 66 Union (west),
#   y grows from the Union Road frontage (north) toward the rear (south).
# Flipping both axes gives an east/north frame with the same handedness as UTM,
# so the fit is a pure rotation + translation.


def _en(px: float, py: float) -> tuple[float, float]:
    return -px, -py


@dataclass(frozen=True)
class SiteFrame:
    fit: RigidFit
    zone: int
    south: bool
    lot_polygon: list[list[float]]

    @property
    def centre_local(self) -> tuple[float, float]:
        xs = [p[0] for p in self.lot_polygon]
        ys = [p[1] for p in self.lot_polygon]
        return (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2

    def to_utm(self, px: float, py: float) -> tuple[float, float]:
        return self.fit.apply(*_en(px, py))

    def to_local(self, e: float, n: float) -> tuple[float, float]:
        x, y = self.fit.invert(e, n)
        return -x, -y

    @property
    def centre_utm(self) -> tuple[float, float]:
        return self.to_utm(*self.centre_local)

    @property
    def centre_wgs84(self) -> tuple[float, float]:
        return utm_to_wgs84(*self.centre_utm, self.zone, self.south)

    @property
    def convergence_deg(self) -> float:
        lat, lon = self.centre_wgs84
        return grid_convergence_deg(lat, lon, self.zone)

    @property
    def bearing_true_deg(self) -> float:
        """Counter-clockwise rotation from the lot east/north axes to true east/north.

        The 3D viewer applies it to the building root about +Y; sun vectors are true-north based.
        """
        return self.fit.rotation_deg - self.convergence_deg

    def contains(self, px: float, py: float) -> bool:
        inside = False
        pts = self.lot_polygon
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
        return inside


def fit_site_frame(control: dict, study: Path) -> tuple[SiteFrame, list[dict], GeoTransform | None]:
    """Fit lot corners digitised on the georeferenced orthophoto (pixel centre convention)."""
    ortho = control.get("orthophoto")
    gt = read_geotiff_transform(study / ortho) if ortho and (study / ortho).is_file() else None
    local, world, rows = [], [], []
    for cp in control["control_points"]:
        if "utm" in cp:
            e, n = cp["utm"]
        elif gt is not None:
            col, row = cp["ortho_px"]
            e, n = gt.pixel_to_map(col + 0.5, row + 0.5)
        else:
            raise FileNotFoundError(f"Control point {cp['id']} needs the orthophoto {ortho}")
        local.append(_en(*cp["local"]))
        world.append((e, n))
        rows.append({**cp, "utm": [round(e, 3), round(n, 3)]})
    fit = fit_rigid_2d(local, world)
    for row, res in zip(rows, fit.residuals_m):
        row["residual_m"] = res
    crs = control["crs"]
    frame = SiteFrame(fit, int(crs["utm_zone"]), bool(crs["south"]), control["lot_polygon"])
    return frame, rows, gt

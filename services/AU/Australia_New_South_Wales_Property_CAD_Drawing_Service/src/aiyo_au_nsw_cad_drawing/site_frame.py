"""Site frame shared by street-at-bottom CAD plans and the north-up scene."""

import math


def site_rotation(model) -> float:
    """Lot-to-true-north rotation (deg, CCW). Positive local x runs toward 66 Union.

    A georeferenced existing site model wins; otherwise the R01 estimate pending survey.
    """
    fitted = model.source.get("site_frame", {}).get("bearing_true_deg")
    if fitted is not None:
        return float(fitted)
    return -18.0 if model.source.get("study_id") == "APT_9S" else 0.0


def penrith_june21_sun_vector(hour: float) -> tuple[float, float, float]:
    """Unit vector in east, up, south coordinates at local solar time."""
    lat, dec, ha = map(math.radians, (-33.75, 23.44, (hour - 12) * 15))
    up = math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(ha)
    east = -math.cos(dec) * math.sin(ha)
    north = math.cos(lat) * math.sin(dec) - math.sin(lat) * math.cos(dec) * math.cos(ha)
    return east, up, -north


def shadow_offset(model, hour: float) -> tuple[float, float]:
    """Displacement in metres on a frontage-down sheet (+right west, +down north)."""
    east, up, south = penrith_june21_sun_vector(hour)
    a = math.radians(site_rotation(model))
    k = model.top / up
    return k * (east * math.cos(a) - south * math.sin(a)), k * (
        south * math.cos(a) + east * math.sin(a)
    )

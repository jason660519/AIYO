"""Site frame shared by street-at-bottom CAD plans and the north-up scene."""

import math

SYDNEY_LATITUDE = -33.87  # when the case profile gives none
JUNE, DECEMBER = 23.44, -23.44  # solar declination at the solstices, degrees


def site_rotation(model) -> float:
    """Lot-to-true-north rotation (deg, CCW). Positive local x runs toward the x-max neighbour.

    A georeferenced existing site model wins; otherwise the estimate in the case profile, pending survey.
    """
    fitted = model.source.get("site_frame", {}).get("bearing_true_deg")
    if fitted is not None:
        return float(fitted)
    return float((model.profile or {}).get("approx_bearing_deg", 0.0))


def site_latitude(model) -> float:
    return float((model.profile or {}).get("latitude", SYDNEY_LATITUDE))


def sun_vector(hour: float, latitude: float, declination: float) -> tuple[float, float, float]:
    """Unit vector in east, up, south coordinates at local solar time."""
    lat, dec, ha = map(math.radians, (latitude, declination, (hour - 12) * 15))
    up = math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(ha)
    east = -math.cos(dec) * math.sin(ha)
    north = math.cos(lat) * math.sin(dec) - math.sin(lat) * math.cos(dec) * math.cos(ha)
    return east, up, -north


def june21_sun_vector(hour: float, latitude: float) -> tuple[float, float, float]:
    return sun_vector(hour, latitude, JUNE)


def _on_sheet(model, east: float, south: float) -> tuple[float, float]:
    """Direction toward the sun on a frontage-down sheet (+right west, +down north)."""
    a = math.radians(site_rotation(model))
    return south * math.sin(a) - east * math.cos(a), -south * math.cos(a) - east * math.sin(a)


def sun_path(model, declination: float) -> list[tuple[float, float]]:
    """Stereographic sun path on a frontage-down sheet, unit radius at the horizon."""
    points = []
    for i in range(4 * 24 + 1):
        east, up, south = sun_vector(i / 4, site_latitude(model), declination)
        if up > 0:
            x, y = _on_sheet(model, east, south)
            points.append((x / (1 + up), y / (1 + up)))
    return points


def rear_sun_hours(model) -> float:
    """Hours between 9 am and 3 pm on 21 June when the sun is in front of the rear facade."""
    lit = 0
    for i in range(24):
        east, _, south = june21_sun_vector(9 + (i + 0.5) / 4, site_latitude(model))
        lit += _on_sheet(model, east, south)[1] < 0
    return lit / 4


def rear_sun_text(model) -> str:
    hours = rear_sun_hours(model)
    sun = f"can get up to {hours:g} h of" if hours else "gets no"
    text = f"Rear glazing {sun} direct sun from 9 am to 3 pm on 21 June."
    yard = max(y for _, y in model.vertices) - model.y - model.depth
    if -shadow_offset(model, 12)[1] >= yard:
        text += f" At noon the building's shadow covers the {yard:.1f} m deep rear yard."
    return text


def shadow_offset(model, hour: float) -> tuple[float, float]:
    """Displacement in metres on a frontage-down sheet (+right west, +down north)."""
    east, up, south = june21_sun_vector(hour, site_latitude(model))
    a = math.radians(site_rotation(model))
    k = model.top / up
    return k * (east * math.cos(a) - south * math.sin(a)), k * (
        south * math.cos(a) + east * math.sin(a)
    )

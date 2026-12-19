"""NSW landscape controls applied to a country-neutral layout from aiyo_all_countries_shared.landscape."""

from __future__ import annotations

ADG_3E1 = "NSW Apartment Design Guide (2015) Objective 3E-1 design criteria"
ADG_3D1 = "NSW Apartment Design Guide (2015) Objective 3D-1 design criteria"
ADG_DEEP_SOIL_PCT = 7.0


def adg_deep_soil_min_dim(site_area_m2: float) -> float:
    """Minimum deep-soil dimension by site area; below 650 m2 the ADG sets no minimum dimension."""
    if site_area_m2 < 650:
        return 0.0
    return 3.0 if site_area_m2 <= 1500 else 6.0


def check_landscape(layout: dict) -> list[dict]:
    site = layout["site_area_m2"]
    deep = next((z["area_m2"] for z in layout["zones"] if z["kind"] == "deep_soil"), 0.0)
    pct = 100 * deep / site if site else 0.0
    need = ADG_DEEP_SOIL_PCT * site / 100
    trees = [p for p in layout["plants"] if p.get("category") == "tree"]
    return [
        {
            "id": "ADG-3E-1",
            "status": "PASS" if pct >= ADG_DEEP_SOIL_PCT else "FAIL",
            "message": (
                f"Deep soil {deep:.1f} m² = {pct:.1f}% of {site:.1f} m² (min {ADG_DEEP_SOIL_PCT:.0f}% = {need:.1f} m², "
                f"min dimension {layout['deep_soil_min_dim_m']:.0f} m)"
            ),
            "source": ADG_3E1,
        },
        {
            "id": "ADG-3D-1",
            "status": "HOLD",
            "message": "Communal open space (25% of site area) is not modelled yet; rooftop or podium COS to be designed.",
            "source": ADG_3D1,
        },
        {
            "id": "PENRITH-DCP-LANDSCAPE",
            "status": "HOLD",
            "message": f"{len(trees)} trees placed. Penrith DCP landscaped-area and tree-planting controls not yet encoded; verify before DA.",
            "source": "Penrith Development Control Plan 2014 (to be confirmed)",
        },
    ]

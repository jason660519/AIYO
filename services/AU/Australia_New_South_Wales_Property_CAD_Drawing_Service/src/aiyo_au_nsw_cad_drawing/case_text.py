"""Case wording for engine sheets.

Engine code never names a street, a neighbour, a council plan or a survey. It writes tokens such as
`{east_no} {street_short}`, and the sheet fills them from the case profile. A token in capitals gives
the value in capitals. Findings that belong to one site (survey results, access decisions) are whole
sentences under `facts` in the same profile.
"""

import json
import re
from pathlib import Path

from .naming import shorten

SITE_CONTEXT = "02_Site_Intelligence/site_context.json"
NOT_RECORDED = "Not recorded"
_TOKEN = re.compile(r"\{([A-Za-z0-9_]+)\}")
_STREET_TYPE = re.compile(r"\s+(Road|Street|Avenue|Highway|Lane|Place|Drive|Circuit|Parade|Crescent|Way)$", re.IGNORECASE)


def load_profile(study: Path, profile: dict) -> dict:
    """An option's profile on top of what is true for the whole site."""
    path = study.resolve() / SITE_CONTEXT
    return {**json.loads(path.read_text(encoding="utf-8")), **profile} if path.is_file() else profile


def neighbour(profile: dict | None, side: str) -> dict:
    return next((n for n in (profile or {}).get("neighbours", []) if n["id"] == side), {})


def tokens(profile: dict | None) -> dict[str, str]:
    p = profile or {}
    street = str(p.get("street") or "Street")
    rear = str(p.get("rear") or "Rear Street")
    suburb = re.sub(r"\s+(NSW|VIC|QLD|SA|WA|TAS|ACT|NT)\b.*$", "", str(p.get("locality") or "Council"))
    number = re.match(r"\s*(\d+[A-Za-z]?(?:-\d+[A-Za-z]?)?)\s", str(p.get("address") or ""))
    out = {
        "street": street,
        "street_short": shorten(street),
        "street_name": _STREET_TYPE.sub("", street),
        "rear": rear,
        "rear_short": shorten(rear),
        "site_no": number[1] if number else "Site",
        "suburb": suburb,
        "lep": p.get("lep") or f"{suburb} LEP",
        "dcp": p.get("dcp") or f"{suburb} DCP",
    }
    out["instruments"] = p.get("instruments") or f"{out['lep']} & {out['dcp']}"
    for side in ("east", "west"):
        n = neighbour(p, side)
        out[f"{side}_no"] = str(p.get(side) or side.title())
        for key in ("storeys", "ridge_m", "wall_to_wall_m", "plan_label", "plan_note", "outlook", "balcony_m"):
            out[f"{side}_{key}"] = str(n.get(key, "—"))
        gap = n.get("wall_to_wall_m")
        out[f"{side}_wall_to_wall_mm"] = f"{round(gap * 1000):,}" if gap else "—"
    for key, value in p.get("facts", {}).items():
        out[f"fact_{key}"] = value
    return out


def fill(table: dict[str, str], text: str) -> str:
    """Replace tokens. A fact the case has not recorded says so instead of borrowing another site's."""

    def value(match):
        key = match[1]
        found = table.get(key.lower())
        if found is None:
            if not key.lower().startswith("fact_"):
                return match[0]
            found = NOT_RECORDED
        return found.upper() if key.isupper() else found

    return _TOKEN.sub(value, text)


def fill_for(profile: dict | None, text: str) -> str:
    return fill(tokens(profile), text)

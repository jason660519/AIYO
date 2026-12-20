"""One naming rule for options and drawings.

Option label:  64 Union Rd, Penrith · STH-G8-NB · Shop top housing G+8, no basement
Drawing file:  64-Union-Rd-Penrith_STH-G8-NB_A-100_Ground-Floor-and-Site-Plan_R01.svg

An underscore separates fields and a hyphen joins words inside a field. An option code reads
<type>-<storeys above ground>-<basement>: B1, B2 or NB for no basement, left out while undecided.
"""

import re

_SHORT = {"Road": "Rd", "Street": "St", "Avenue": "Ave", "Highway": "Hwy"}


def short_address(profile: dict) -> str:
    """`64 Union Road` + `Penrith NSW 2750` (or both in `address`) -> `64 Union Rd, Penrith`."""
    street, _, rest = str(profile.get("address") or "Unnamed site").partition(",")
    for long, short in _SHORT.items():
        street = re.sub(rf"\b{long}\b", short, street, flags=re.IGNORECASE)
    place = re.sub(r"\s+(NSW|VIC|QLD|SA|WA|TAS|ACT|NT)\b.*$", "", (rest or profile.get("locality") or "").strip())
    return f"{street.strip()}, {place}" if place else street.strip()


def option_label(profile: dict, code: str, title: str) -> str:
    return " · ".join(part for part in (short_address(profile), code, title) if part)


def field(text: str) -> str:
    """One ASCII file name field: words joined by hyphens."""
    return re.sub(r"[^A-Za-z0-9.]+", "-", text.replace("&", " and ").replace("+", " plus ")).strip("-.")


def drawing_stem(profile: dict, code: str, *parts: str) -> str:
    return "_".join(p for p in (field(short_address(profile)), field(code), *map(field, parts)) if p)


def sheet_filename(profile: dict, code: str, sheet_id: str, title: str, rev: str) -> str:
    return drawing_stem(profile, code, sheet_id, title, rev) + ".svg"

"""One naming rule for options and drawings.

Option label:  12 Sample Rd, Suburb · STH-G8-NB · Shop top housing G+8, no basement
Drawing file:  12-Sample-Rd-Suburb_STH-G8-NB_A-100_Ground-Floor-and-Site-Plan_R01.svg

An underscore separates fields and a hyphen joins words inside a field. An option code reads
<type>-<storeys above ground>-<basement>: B1, B2 or NB for no basement, left out while undecided.
"""

import re

_SHORT = {"Road": "Rd", "Street": "St", "Avenue": "Ave", "Highway": "Hwy"}


def shorten(text: str) -> str:
    for long, short in _SHORT.items():
        text = re.sub(rf"\b{long}\b", short, text, flags=re.IGNORECASE)
    return text


def short_address(profile: dict) -> str:
    """`12 Sample Road` + `Suburb NSW 2000` (or both in `address`) -> `12 Sample Rd, Suburb`."""
    street, _, rest = str(profile.get("address") or "Unnamed site").partition(",")
    street = shorten(street)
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

#!/usr/bin/env python3
"""Validate case study folder names against CONTRIBUTING.md naming rules.

Expected pattern:
  {Country}_{State}_{Postcode}_{Suburb}_{StreetAddress}_{ApplyYear}_{Storeys}F_{PropertyType}_{Outcome}

Examples:
  AU_NSW_2750_Penrith_64_Union_Road_2022_10F_Apt_Approved
  AU_NSW_2760_St_Marys_14-18_Phillip_Street_2020_5F_Apt_Approved
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CASE_STUDY_ROOT = REPO_ROOT / "case_studies"
RULES_DIR = Path(__file__).resolve().parent / "rules"

ALLOWED_OUTCOMES = {
    "Approved",
    "Refused",
    "Pending",
    "Withdrawn",
    "Surrendered",
    "TBD",
}

ABBREVIATED_STREET_TYPES = {
    "st": "Street",
    "rd": "Road",
    "hwy": "Highway",
    "cct": "Circuit",
    "ave": "Avenue",
    "blvd": "Boulevard",
    "dr": "Drive",
    "pl": "Place",
    "cr": "Crescent",
    "cres": "Crescent",
    "ln": "Lane",
    "pde": "Parade",
    "tce": "Terrace",
    "cl": "Close",
    "ct": "Court",
}

ALLOWED_CHARS_RE = re.compile(r"^[A-Za-z0-9_-]+$")
COUNTRY_RE = re.compile(r"^[A-Z]{2}$")
GENERIC_STATE_RE = re.compile(r"^[A-Z]{2,3}$")
GENERIC_POSTCODE_RE = re.compile(r"^[A-Za-z0-9]{3,10}$")
YEAR_RE = re.compile(r"^(19|20)\d{2}$")
STOREYS_RE = re.compile(r"^([1-9]\d*|TBD)F$")
CATEGORY_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
STREET_NUMBER_RANGE_RE = re.compile(r"^\d+[A-Za-z]?-\d+[A-Za-z]?$")
PROPERTY_TYPE_TOKEN_RE = re.compile(r"^[A-Za-z][A-Za-z0-9]*$")


def load_country_rules() -> dict[str, dict]:
    rules: dict[str, dict] = {}
    if not RULES_DIR.is_dir():
        return rules
    for rule_file in sorted(RULES_DIR.glob("*.json")):
        data = json.loads(rule_file.read_text(encoding="utf-8"))
        country_code = str(data.get("country", rule_file.stem)).upper()
        rules[country_code] = data
    return rules


def validate_folder_name(name: str, country_rules: dict[str, dict]) -> list[str]:
    errors: list[str] = []

    if not ALLOWED_CHARS_RE.match(name):
        errors.append(
            "contains disallowed characters (use English letters, Arabic numerals, and '_' only; "
            "'-' is allowed only for street number ranges like '14-18')"
        )
        return errors

    if "__" in name or name.startswith("_") or name.endswith("_"):
        errors.append("contains leading, trailing, or consecutive underscores")

    tokens = [t for t in name.split("_") if t]
    if len(tokens) < 8:
        errors.append(
            "too few '_' separated segments; expected "
            "{Country}_{State}_{Postcode}_{Suburb}_{StreetAddress}_{ApplyYear}_{Storeys}F_{PropertyType}_{Outcome}"
        )
        return errors

    # Validate hyphens: only permitted inside street number ranges (e.g., 14-18, 614-632)
    for token in tokens:
        if "-" in token and not STREET_NUMBER_RANGE_RE.match(token):
            errors.append(
                f"invalid hyphen in token '{token}' (use '_' between words; reserve '-' for street number ranges)"
            )

    country, state, postcode = tokens[0], tokens[1], tokens[2]
    if not COUNTRY_RE.match(country):
        errors.append(f"invalid Country '{country}' (expected 2-letter uppercase ISO code, e.g., AU)")

    rule = country_rules.get(country)
    if rule:
        valid_states = set(rule.get("states", []))
        if valid_states and state not in valid_states:
            errors.append(
                f"invalid State '{state}' for {country} (expected one of: {', '.join(sorted(valid_states))})"
            )
        postcode_re = re.compile(rule["postcode_pattern"])
        if not postcode_re.match(postcode):
            errors.append(
                f"invalid Postcode '{postcode}' for {country} (must match {rule['postcode_pattern']})"
            )
    else:
        if not GENERIC_STATE_RE.match(state):
            errors.append(f"invalid State '{state}' (expected 2-3 uppercase letters)")
        if not GENERIC_POSTCODE_RE.match(postcode):
            errors.append(f"invalid Postcode '{postcode}'")

    outcome = tokens[-1]
    if outcome not in ALLOWED_OUTCOMES:
        errors.append(
            f"invalid Outcome '{outcome}' (expected one of: {', '.join(sorted(ALLOWED_OUTCOMES))})"
        )

    # Locate the {ApplyYear}_{Storeys}F pair from the right (before PropertyType and Outcome)
    year_idx: int | None = None
    for idx in range(len(tokens) - 3, 3, -1):
        if YEAR_RE.match(tokens[idx]) and STOREYS_RE.match(tokens[idx + 1]):
            year_idx = idx
            break

    if year_idx is None:
        errors.append(
            "missing valid '{ApplyYear}_{Storeys}F' segment (e.g., '2022_10F') before PropertyType and Outcome"
        )
        return errors

    location_tokens = tokens[3:year_idx]
    if len(location_tokens) < 2:
        errors.append("must include both Suburb and StreetAddress between Postcode and ApplyYear")
    else:
        street_tail = location_tokens[-1].lower()
        if street_tail in ABBREVIATED_STREET_TYPES:
            full_name = ABBREVIATED_STREET_TYPES[street_tail]
            errors.append(
                f"abbreviated street type '{location_tokens[-1]}' is not allowed; use full name '{full_name}'"
            )

    property_type_tokens = tokens[year_idx + 2 : -1]
    if not property_type_tokens:
        errors.append("missing PropertyType between Storeys and Outcome (e.g., Apt, ShopTop, Office_Hotel)")
    else:
        for pt_token in property_type_tokens:
            if not PROPERTY_TYPE_TOKEN_RE.match(pt_token):
                errors.append(f"invalid PropertyType token '{pt_token}'")

    return errors


def discover_all_case_folders(case_study_root: Path) -> list[Path]:
    """Discover depth-3 case study folders under `<case_study_root>/<collection>/<category>/<case_folder>`."""
    if not case_study_root.is_dir():
        return []
    folders: list[Path] = []
    for collection_dir in sorted(case_study_root.iterdir()):
        if not collection_dir.is_dir() or collection_dir.name.startswith((".", "_")):
            continue
        for category_dir in sorted(collection_dir.iterdir()):
            if not category_dir.is_dir() or category_dir.name.startswith((".", "_")):
                continue
            if not CATEGORY_RE.match(category_dir.name):
                folders.append(category_dir)
                continue
            for case_dir in sorted(category_dir.iterdir()):
                if not case_dir.is_dir() or case_dir.name.startswith((".", "_")):
                    continue
                folders.append(case_dir)
    return folders


def discover_changed_case_folders(case_study_root: Path, base_ref: str) -> list[Path]:
    """Discover depth-3 case study folders added or renamed since `base_ref`."""
    try:
        rel_root = case_study_root.resolve().relative_to(REPO_ROOT.resolve())
    except ValueError as exc:
        raise RuntimeError(f"case study root '{case_study_root}' must be inside repo '{REPO_ROOT}'") from exc

    cmd = ["git", "diff", "--name-only", "--diff-filter=AR", f"{base_ref}...HEAD", "--", str(rel_root)]
    result = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"git diff failed: {result.stderr.strip()}")

    seen: set[Path] = set()
    folders: list[Path] = []
    root_parts_len = len(rel_root.parts)

    for raw_line in result.stdout.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        parts = Path(line).parts
        # Need at least `<rel_root>/<collection>/<category>/<case_folder>/<file>`
        if len(parts) < root_parts_len + 4:
            continue
        collection_name = parts[root_parts_len]
        category_name = parts[root_parts_len + 1]
        case_name = parts[root_parts_len + 2]
        if (
            collection_name.startswith((".", "_"))
            or category_name.startswith((".", "_"))
            or case_name.startswith((".", "_"))
        ):
            continue
        case_dir = REPO_ROOT.joinpath(*parts[: root_parts_len + 3])
        if case_dir.is_dir() and case_dir not in seen:
            seen.add(case_dir)
            folders.append(case_dir)

    return sorted(folders)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate case study folder names against CONTRIBUTING.md."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=DEFAULT_CASE_STUDY_ROOT,
        help="Path to the 'case_studies' root directory (default: repo 'case_studies/').",
    )
    parser.add_argument(
        "--name",
        action="append",
        default=[],
        help="Validate one or more folder names directly without scanning disk.",
    )
    parser.add_argument(
        "--changed-only",
        action="store_true",
        help="Only validate case study folders added or renamed relative to --base (for PR CI).",
    )
    parser.add_argument(
        "--base",
        default="origin/main",
        help="Git base ref used with --changed-only (default: origin/main).",
    )
    parser.add_argument(
        "--require-readme",
        action="store_true",
        help="Also fail if a scanned case study folder does not contain README.md.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    country_rules = load_country_rules()

    failures: list[tuple[str, list[str]]] = []
    checked_count = 0

    if args.name:
        for name in args.name:
            checked_count += 1
            errs = validate_folder_name(name, country_rules)
            if errs:
                failures.append((name, errs))
    else:
        try:
            folders = (
                discover_changed_case_folders(args.root, args.base)
                if args.changed_only
                else discover_all_case_folders(args.root)
            )
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

        for folder in folders:
            checked_count += 1
            errs = validate_folder_name(folder.name, country_rules)
            if args.require_readme and not (folder / "README.md").is_file():
                errs.append("missing README.md inside case study folder")
            if errs:
                rel_display = (
                    str(folder.resolve().relative_to(REPO_ROOT.resolve()))
                    if folder.resolve().is_relative_to(REPO_ROOT.resolve())
                    else str(folder)
                )
                failures.append((rel_display, errs))

    if failures:
        print(f"FAILED: {len(failures)}/{checked_count} case study folder(s) violate naming rules:\n")
        for target, errs in failures:
            print(f"  - {target}")
            for err in errs:
                print(f"      * {err}")
        print("\nSee CONTRIBUTING.md ('Adding a Case Study') for the folder naming specification.")
        return 1

    print(f"OK: {checked_count} case study folder(s) passed naming validation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

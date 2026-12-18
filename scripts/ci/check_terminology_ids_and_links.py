#!/usr/bin/env python3
"""Validate the terminology registries and every link that points into them.

Rules:
  1. An anchor is unique across all registries, and every canonical anchor has a
     paired legacy "<id>-zh" anchor.
  2. Every registry index lists the terms that registry defines.
  3. No relative link points at a directory with an anchor. A plain directory
     link is allowed; a directory plus an anchor can never resolve.
  4. Every relative link target exists.
  5. A link whose fragment is a registry anchor must point at the registry that
     owns it, and that anchor must exist in the target file.

Usage:
    python3 scripts/ci/check_terminology_ids_and_links.py
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
REGISTRY_GLOB = "terminology/*_TECHNICAL_TERMS_EN_TW.md"

ID_RE = re.compile(r'id="([a-z0-9][a-z0-9\-]*)"')
LINK_RE = re.compile(r"\]\(<([^>\n]+)>\)|\]\(([^()\s]+)\)")
FENCE_RE = re.compile(r"^\s*(?:```|~~~)")
SKIP_PREFIXES = ("http://", "https://", "mailto:", "data:", "tel:")


def markdown_files() -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", "*.md"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return [REPO_ROOT / line for line in result.stdout.splitlines() if line.strip()]


def registry_files() -> list[Path]:
    return sorted(REPO_ROOT.glob(REGISTRY_GLOB))


def check_registries(errors: list[str]) -> dict[str, Path]:
    """Validate registry integrity and return anchor -> owning registry."""
    owner: dict[str, Path] = {}
    for path in registry_files():
        rel = path.relative_to(REPO_ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        ids = ID_RE.findall(text)
        if not ids:
            errors.append(f"{rel}: no anchors found")
            continue
        if "doc_type: terminology_registry" not in text:
            errors.append(f"{rel}: missing 'doc_type: terminology_registry' frontmatter")

        seen: set[str] = set()
        for anchor in ids:
            if anchor in seen:
                errors.append(f"{rel}: duplicate anchor '{anchor}'")
            seen.add(anchor)
            if anchor in owner and owner[anchor] != path:
                errors.append(f"{rel}: anchor '{anchor}' already owned by {owner[anchor].relative_to(REPO_ROOT).as_posix()}")
            owner[anchor] = path

        canonical = [a for a in seen if not a.endswith("-zh")]
        for anchor in canonical:
            if f"{anchor}-zh" not in seen:
                errors.append(f"{rel}: canonical anchor '{anchor}' has no legacy '{anchor}-zh' pair")
            if f"](#{anchor})" not in text:
                errors.append(f"{rel}: index table has no row linking to '#{anchor}'")
    return owner


def check_links(errors: list[str], owner: dict[str, Path]) -> tuple[int, int]:
    checked_links = 0
    checked_anchors = 0
    for source in markdown_files():
        if not source.is_file():
            continue
        rel_source = source.relative_to(REPO_ROOT).as_posix()
        in_fence = False
        for line in source.read_text(encoding="utf-8").splitlines():
            if FENCE_RE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for match in LINK_RE.finditer(line):
                raw = match.group(1) or match.group(2)
                if raw.startswith(SKIP_PREFIXES):
                    continue
                checked_links += 1
                path, sep, fragment = raw.partition("#")
                path = path.strip()

                if path in {"", ".", "./"}:
                    target = source
                else:
                    if "local_workspace" in path.split("/"):
                        continue
                    target = (source.parent / path).resolve()
                    if not target.exists():
                        errors.append(f"{rel_source}: broken link target '{path}'")
                        continue
                    if target.is_dir():
                        if fragment:
                            errors.append(
                                f"{rel_source}: link points at a directory with an anchor '{path}#{fragment}'"
                            )
                        continue

                if not fragment:
                    continue

                anchor_owner = owner.get(fragment)
                if anchor_owner is not None:
                    checked_anchors += 1
                    if target != anchor_owner.resolve():
                        errors.append(
                            f"{rel_source}: '#{fragment}' belongs to "
                            f"{anchor_owner.relative_to(REPO_ROOT).as_posix()}, not {path or 'the same file'}"
                        )
                        continue
                    continue

                if target in registry_files():
                    checked_anchors += 1
                    if f'id="{fragment}"' not in target.read_text(encoding="utf-8"):
                        errors.append(f"{rel_source}: '{path}#{fragment}' has no matching anchor")
    return checked_links, checked_anchors


def main() -> int:
    errors: list[str] = []
    owner = check_registries(errors)
    checked_links, checked_anchors = check_links(errors, owner)

    if errors:
        print(f"FAILED: {len(errors)} terminology problem(s):\n")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(
        f"OK: {len(registry_files())} registries, {len(owner)} anchors, "
        f"{checked_links} links checked, {checked_anchors} anchor links verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

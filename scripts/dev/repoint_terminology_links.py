#!/usr/bin/env python3
"""Repoint terminology links at the category registries.

Before 2026-12-18 the repository had no terminology registry. Links pointed at a
folder plus an anchor, at the current directory plus an anchor, or at a
TECHNICAL_TERMS.md that no longer existed. This tool rewrites those links to the
registry that owns the term.

Only the path changes. The fragment is never rewritten, so every migrated link
can be reviewed by comparing the path alone.

Usage:
    python3 scripts/dev/repoint_terminology_links.py           # dry run
    python3 scripts/dev/repoint_terminology_links.py --apply   # write files
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
REGISTRY_GLOB = "terminology/*_TECHNICAL_TERMS_EN_TW.md"
INDEX_PATH = "terminology/README.md"
OLD_DIR_NAME = "NSW_Construction_and_DA_Terminology"
OLD_FILE_NAME = "TECHNICAL_TERMS.md"

ID_RE = re.compile(r'id="([a-z0-9][a-z0-9\-]*)"')
LINK_RE = re.compile(r"\]\(<([^>\n]+)>\)|\]\(([^()\s]+)\)")
FENCE_RE = re.compile(r"^\s*(?:```|~~~)")


def tracked_markdown() -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", "*.md"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return [REPO_ROOT / line for line in result.stdout.splitlines() if line.strip()]


def build_term_map() -> dict[str, str]:
    """Map every anchor to the repo-relative registry that owns it."""
    term_map: dict[str, str] = {}
    duplicates: list[str] = []
    for path in sorted(REPO_ROOT.glob(REGISTRY_GLOB)):
        rel = path.relative_to(REPO_ROOT).as_posix()
        for anchor in ID_RE.findall(path.read_text(encoding="utf-8")):
            if anchor in term_map and term_map[anchor] != rel:
                duplicates.append(f"{anchor} ({term_map[anchor]} and {rel})")
            term_map[anchor] = rel
    if duplicates:
        raise SystemExit("duplicate anchors across registries: " + ", ".join(sorted(set(duplicates))))
    return term_map


def relative_from(source: Path, repo_relative_target: str) -> str:
    target = REPO_ROOT / repo_relative_target
    return os.path.relpath(target, source.parent).replace(os.sep, "/")


def rewrite_line(line: str, source: Path, term_map: dict[str, str], stats: dict[str, int], warnings: list[str]) -> str:
    def replace(match: re.Match[str]) -> str:
        raw = match.group(1) or match.group(2)
        path, sep, fragment = raw.partition("#")
        clean_path = path.rstrip("/")
        points_at_dir = clean_path.endswith(OLD_DIR_NAME)
        points_at_note = OLD_DIR_NAME in clean_path and clean_path.endswith(".md")
        is_old_file = clean_path.endswith(OLD_FILE_NAME)
        is_self_dir = clean_path in {".", "./"}

        if not (points_at_dir or points_at_note or is_old_file or is_self_dir):
            return match.group(0)

        if fragment:
            owner = term_map.get(fragment)
            if owner is None:
                if points_at_note or is_self_dir:
                    # A heading anchor that belongs to the note itself, or a local
                    # anchor of this file. Not a terminology link.
                    stats["local_anchor_kept"] += 1
                    return match.group(0)
                warnings.append(f"{source.relative_to(REPO_ROOT)}: {raw} (no registry owns this anchor)")
                stats["unresolved"] += 1
                return match.group(0)
            new_target = relative_from(source, owner) + "#" + fragment
            stats["rewritten_with_anchor"] += 1
        else:
            if not (points_at_dir or is_old_file):
                # A link to a note file inside the old folder. Leave it alone.
                stats["note_link_kept"] += 1
                return match.group(0)
            new_target = relative_from(source, INDEX_PATH)
            stats["rewritten_folder_link"] += 1

        if new_target == raw:
            return match.group(0)
        return "](" + new_target + ")"

    return LINK_RE.sub(replace, line)


def process(source: Path, term_map: dict[str, str], stats: dict[str, int], warnings: list[str]) -> tuple[bool, str]:
    original = source.read_text(encoding="utf-8")
    out_lines: list[str] = []
    in_fence = False
    for line in original.splitlines(keepends=True):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            out_lines.append(line)
            continue
        out_lines.append(line if in_fence else rewrite_line(line, source, term_map, stats, warnings))
    updated = "".join(out_lines)
    return updated != original, updated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true", help="Write the rewritten files (default: dry run).")
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])

    term_map = build_term_map()
    stats = {
        "rewritten_with_anchor": 0,
        "rewritten_folder_link": 0,
        "note_link_kept": 0,
        "local_anchor_kept": 0,
        "unresolved": 0,
    }
    warnings: list[str] = []
    changed: list[Path] = []

    for source in tracked_markdown():
        if not source.is_file():
            continue
        did_change, updated = process(source, term_map, stats, warnings)
        if not did_change:
            continue
        changed.append(source)
        if args.apply:
            source.write_text(updated, encoding="utf-8")

    mode = "APPLIED" if args.apply else "DRY RUN"
    print(f"{mode}: {len(term_map)} anchors known, {len(changed)} file(s) changed")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    for path in changed:
        print(f"  changed: {path.relative_to(REPO_ROOT)}")
    if warnings:
        print(f"\n{len(warnings)} unresolved terminology link(s):")
        for warning in warnings:
            print(f"  - {warning}")
        return 1
    print("\nNo unresolved terminology links.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

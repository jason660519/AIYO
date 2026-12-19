from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
REGISTER = ROOT / "docs" / "04_quality" / "3d_pitfalls_register.md"
ALIASES = {
    "CAD": "services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/tests",
    "ESM": "services/AU/Australia_New_South_Wales_Existing_Site_Model_Service/tests",
    "GEO": "packages/All_Countries_Shared/tests",
}
DOC_GLOBS = ("docs/**/*.md", "services/**/docs/**/*.md", "services/**/README.md", ".agents/skills/**/*.md", "AGENTS.md")
EAST_NORTH_DEFAULT = re.compile(r"x[-\s]?east\s*,\s*y[-\s]?north", re.IGNORECASE)


def test_no_default_east_north_axis_in_docs() -> None:
    offenders = []
    for pattern in DOC_GLOBS:
        for path in ROOT.glob(pattern):
            if path == REGISTER:
                continue
            if EAST_NORTH_DEFAULT.search(path.read_text(encoding="utf-8")):
                offenders.append(str(path.relative_to(ROOT)))
    assert not offenders, f"docs assume x-east/y-north; lot axes are per-case: {offenders}"


def test_pitfalls_register_guards_exist() -> None:
    rows = [line for line in REGISTER.read_text(encoding="utf-8").splitlines() if re.match(r"\|\s*P\d+", line)]
    assert rows
    for row in rows:
        cells = [c.strip() for c in row.strip("|").split("|")]
        pid, guard, status = cells[0], cells[4], cells[5]
        refs = re.findall(r"`(\w+)/([\w./]+\.py)::(test_\w+)`", guard)
        if status == "CLOSED":
            assert refs, f"{pid} is CLOSED without a guard test"
        else:
            assert status.startswith("OPEN"), f"{pid} has unknown status {status!r}"
        for alias, rel, name in refs:
            path = ROOT / ALIASES[alias] / rel
            assert path.is_file(), f"{pid}: missing {path}"
            assert f"def {name}(" in path.read_text(encoding="utf-8"), f"{pid}: {name} not in {rel}"


def test_package_data_files_are_not_gitignored() -> None:
    """The root .gitignore is an allowlist; a schema outside schemas/ is silently left out of the repo."""
    import shutil
    import subprocess

    import pytest

    if not shutil.which("git") or not (ROOT / ".git").exists():
        pytest.skip("not a git checkout")
    data = [str(p.relative_to(ROOT)) for p in ROOT.glob("packages/*/src/**/*.json") if "__pycache__" not in p.parts]
    ignored = subprocess.run(["git", "check-ignore", *data], cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert not ignored, f"ignored by .gitignore allowlist: {ignored}"

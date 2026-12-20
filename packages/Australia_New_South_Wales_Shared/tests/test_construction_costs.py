import csv
import importlib.util
import io
import re
import shutil
from datetime import date, datetime
from pathlib import Path

import pytest
from aiyo_au_nsw_shared.functions.construction_costs import DATA, load_rates

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts/scheduled/construction_cost_check/check_construction_costs.py"


def _check():
    spec = importlib.util.spec_from_file_location("check_construction_costs", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_every_rate_has_a_source_and_escalates_from_its_price_date():
    rates = load_rates()
    assert all(r.source and r.locator and r.url.startswith("https://") for r in rates.values())
    assert rates["BLD-RES-10-S"].factor == pytest.approx(164.2 / 160.0)
    assert rates["PCT-CONTINGENCY"].factor == 1.0


def test_a_rate_without_a_source_is_refused(tmp_path):
    for name in ("rates.csv", "sources.csv", "escalation.json"):
        shutil.copy(DATA / name, tmp_path / name)
    with (tmp_path / "rates.csv").open("a", newline="") as handle:
        csv.writer(handle).writerow(["X", "Guess", "Sydney", "m2", 1, 2, "2025-Q4", "no", "", "", ""])
    with pytest.raises(ValueError):
        load_rates(tmp_path)


def test_check_reads_the_series_and_flags_only_real_changes():
    import openpyxl

    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = "Data1"
    for row in (["Series ID", "A1", "A2333676X"], [datetime(2026, 9, 1), 1, 164.2], [datetime(2026, 12, 1), 1, 165.0], [datetime(2027, 3, 1), 1, None]):
        sheet.append(row)
    buffer = io.BytesIO()
    book.save(buffer)
    check = _check()
    assert check.latest_index(buffer.getvalue(), "A2333676X") == ("2026-12", 165.0)
    assert check.findings(date(2027, 1, 30), "2026-12", 165.0) == []
    assert "+2.9%" in check.findings(date(2027, 1, 30), "2026-12", 169.0)[0]
    assert any("RLB-2026" in f for f in check.findings(date(2027, 5, 1), "2027-03", 165.0))
    assert check.recent_quarters(date(2027, 1, 30)) == [(2026, 12), (2026, 9), (2026, 6)]


def test_scheduled_workflows_are_named_and_registered():
    table = (ROOT / "scripts/scheduled/README.md").read_text(encoding="utf-8")
    for path in (ROOT / ".github/workflows").glob("*.yml"):
        if re.search(r"^\s+schedule:", path.read_text(encoding="utf-8"), re.M):
            assert path.name.startswith("scheduled-") and path.name in table, f"Register {path.name} in scripts/scheduled/README.md"

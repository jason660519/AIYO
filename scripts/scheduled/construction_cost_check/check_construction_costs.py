#!/usr/bin/env python3
"""Has the ABS construction index moved enough to review the NSW cost rates?

    uv run python scripts/scheduled/construction_cost_check/check_construction_costs.py [--workbook FILE] [--issue]

Prints the finding. With --issue it opens one GitHub issue through `gh` when a review is due.
Exit code 0 means the check ran; 1 means it could not, so a broken source never looks like "no change".
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen

DATA = Path(__file__).resolve().parents[3] / "packages/Australia_New_South_Wales_Shared/data/construction_costs"
URL = "https://www.abs.gov.au/statistics/economy/price-indexes-and-inflation/producer-price-indexes-australia/{}-{}/6427017.xlsx"
MAX_SOURCE_MONTHS = 13
QUARTERS = {3: "mar", 6: "jun", 9: "sep", 12: "dec"}


def recent_quarters(today: date) -> list[tuple[int, int]]:
    """The last three ended quarters, newest first."""
    year, month = today.year, (today.month - 1) // 3 * 3
    out = []
    for _ in range(3):
        if month == 0:
            year, month = year - 1, 12
        out.append((year, month))
        month -= 3
    return out


def download(today: date) -> bytes:
    for year, month in recent_quarters(today):
        try:
            with urlopen(Request(URL.format(QUARTERS[month], year), headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as reply:
                body = reply.read()
        except OSError:
            continue
        if body[:2] == b"PK":
            return body
    raise RuntimeError("No ABS Table 17 workbook found for the last three quarters")


def latest_index(workbook: bytes, series_id: str) -> tuple[str, float]:
    import openpyxl

    sheet = openpyxl.load_workbook(io.BytesIO(workbook), read_only=True, data_only=True)["Data1"]
    rows = list(sheet.iter_rows(values_only=True))
    ids = next(r for r in rows if r[0] == "Series ID")
    column = ids.index(series_id)
    last = [r for r in rows if hasattr(r[0], "strftime") and isinstance(r[column], (int, float))][-1]
    return last[0].strftime("%Y-%m"), float(last[column])


def findings(today: date, quarter: str, value: float, folder: Path = DATA) -> list[str]:
    setup = json.loads((folder / "escalation.json").read_text(encoding="utf-8"))
    applied = setup["index"][setup["applied_quarter"]]
    change = (value / applied - 1) * 100
    out = []
    if abs(change) > setup["threshold_pct"]:
        out.append(f"The index moved {change:+.1f}%, from {applied} ({setup['applied_quarter']}) to {value} ({quarter}). Series {setup['series_id']}, {setup['page']}")
    with (folder / "sources.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            try:
                year, month = map(int, row["published"].split("-")[:2])
            except ValueError:
                continue
            age = (today.year - year) * 12 + today.month - month
            if row["source_id"].startswith(("RLB", "PCC", "DPHI")) and age > MAX_SOURCE_MONTHS:
                out.append(f"{row['source_id']} is {age} months old. Look for a new edition: {row['url']}")
    return out


def open_issue(quarter: str, found: list[str]) -> str:
    title = f"Review NSW construction cost rates ({quarter})"
    listed = subprocess.run(
        ["gh", "issue", "list", "--state", "all", "--search", f'in:title "{title}"', "--json", "title"],
        check=True, capture_output=True, text=True,
    ).stdout
    if any(i["title"] == title for i in json.loads(listed)):
        return "An issue for this quarter already exists."
    body = "\n".join(f"- {f}" for f in found) + "\n\nSteps: packages/Australia_New_South_Wales_Shared/data/construction_costs/README.md"
    return subprocess.run(["gh", "issue", "create", "--title", title, "--body", body], check=True, capture_output=True, text=True).stdout.strip()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--workbook", type=Path, help="use a saved ABS Table 17 workbook")
    parser.add_argument("--issue", action="store_true", help="open a GitHub issue when a review is due")
    args = parser.parse_args(argv)
    today = date.today()
    try:
        series = json.loads((DATA / "escalation.json").read_text(encoding="utf-8"))["series_id"]
        quarter, value = latest_index(args.workbook.read_bytes() if args.workbook else download(today), series)
    except Exception as exc:  # any failure must be visible in the workflow run
        print(f"error: {exc}", file=sys.stderr)
        return 1
    found = findings(today, quarter, value)
    print(f"Latest index {value} ({quarter}). " + ("Review due:" if found else "No review needed."))
    print("\n".join(f"- {f}" for f in found))
    if found and args.issue:
        print(open_issue(quarter, found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Sourced construction cost rates for NSW studies. A rate without a source cannot be loaded."""

import csv
import json
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).resolve().parents[3] / "data" / "construction_costs"
ACCESS = {"read", "read_local_copy", "search_extract"}


@dataclass(frozen=True)
class Rate:
    rate_id: str
    item: str
    unit: str
    low: float
    high: float
    price_basis: str
    factor: float
    source: str
    locator: str
    url: str
    access: str
    notes: str

    @property
    def mid(self) -> float:
        return (self.low + self.high) / 2


def _rows(name: str, folder: Path) -> list[dict]:
    with (folder / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def load_escalation(folder: Path = DATA) -> dict:
    return json.loads((folder / "escalation.json").read_text(encoding="utf-8"))


def _index_quarter(price_basis: str) -> str:
    """`2025-Q4` -> `2025-12`, the ABS quarter label."""
    year, quarter = price_basis.split("-Q")
    return f"{year}-{int(quarter) * 3:02d}"


def load_rates(folder: Path = DATA) -> dict[str, Rate]:
    """Rates by id, with the factor that brings each one to the applied ABS quarter."""
    sources = {s["source_id"]: s for s in _rows("sources.csv", folder)}
    index = load_escalation(folder)
    out: dict[str, Rate] = {}
    for row in _rows("rates.csv", folder):
        rid = row["rate_id"]
        cited = [sources.get(s) for s in row["source_id"].split(";")]
        if rid in out or not row["locator"] or None in cited or any(
            not s["url"].startswith("https://") or s["access"] not in ACCESS for s in cited
        ):
            raise ValueError(f"{rid}: duplicate id, or a source, link or page is missing")
        low, high = float(row["low"]), float(row["high"])
        if not 0 <= low <= high:
            raise ValueError(f"{rid}: low and high are out of order")
        factor = 1.0
        if row["escalate"] == "yes":
            factor = index["index"][index["applied_quarter"]] / index["index"][_index_quarter(row["price_basis"])]
        out[rid] = Rate(
            rid, row["item"], row["unit"], low, high, row["price_basis"], factor,
            "; ".join(f"{s['publisher']}, {s['title']}" for s in cited), row["locator"],
            cited[0]["url"], cited[0]["access"], row["notes"],
        )
    return out

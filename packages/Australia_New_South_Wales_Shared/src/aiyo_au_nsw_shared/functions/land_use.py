"""Land Use Table rules and the port that supplies zone tables."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

RESIDENTIAL_GROUP = 'residential accommodation'
RESIDENTIAL_USES = (
    'dwelling house',
    'secondary dwelling',
    'dual occupancy',
    'multi dwelling housing',
    'residential flat building',
    'shop top housing',
)


class LandUse(StrEnum):
    PERMITTED = 'permitted'
    PROHIBITED = 'prohibited'


@dataclass(frozen=True)
class ZoneTable:
    instrument: str
    zone: str
    version_date: str   # ISO date the instrument version took effect
    retrieved_on: str   # ISO date the text was read
    url: str
    permitted: frozenset[str]   # with or without consent
    prohibited: frozenset[str]
    unlisted: LandUse           # the zone's "any other development" rule


class LandUseTables(Protocol):
    def zone_table(self, instrument: str, zone: str, as_of: str) -> ZoneTable | None: ...


def land_use(table: ZoneTable, use: str) -> LandUse:
    """A term named on its own outranks its group term (Standard Instrument cl 2.3(3)(b))."""
    for term in (use, RESIDENTIAL_GROUP):
        if term in table.prohibited:
            return LandUse.PROHIBITED
        if term in table.permitted:
            return LandUse.PERMITTED
    return table.unlisted

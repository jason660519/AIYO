"""Use case: turn dated evidence into an option screening result.

The provider (synthetic or real adapter) supplies controls and candidate
options for a jurisdiction. The engine applies the domain rules, decides
whether delivery must stop for a missing critical check and states a capacity
claim only as a concept.
"""

from dataclasses import dataclass
from typing import Protocol

from aiyo_all_countries_shared.evidence.domain import (
    CapacityClass, Control, ControlStatus, Option, OptionResult, OptionStatus,
    ScreeningResult, assess_control, assess_option,
)


class EvidenceProvider(Protocol):
    def known(self, jurisdiction: str) -> bool: ...
    def controls(self, jurisdiction: str) -> tuple[Control, ...]: ...
    def options(self, jurisdiction: str, purpose: str) -> tuple[Option, ...]: ...


@dataclass(frozen=True)
class CapacityClaim:
    label: str
    count: int | None
    basis: str
    classification: CapacityClass


def screen(provider: EvidenceProvider, jurisdiction: str, parcel_ids: tuple[str, ...],
           purpose: str, as_of: str,
           disclosed: frozenset[str] = frozenset()) -> ScreeningResult:
    """`disclosed` names unknown critical checks the report states openly instead of blocking."""
    controls = tuple(assess_control(c) for c in provider.controls(jurisdiction))
    by_name = {c.name: c for c in controls}
    options = tuple(assess_option(o, by_name) for o in provider.options(jurisdiction, purpose))
    blocked = tuple(c.name for c in controls
                    if c.critical and c.status is ControlStatus.UNKNOWN
                    and c.name not in disclosed)
    return ScreeningResult(
        jurisdiction=jurisdiction, purpose=purpose, parcel_ids=tuple(sorted(parcel_ids)),
        as_of=as_of, controls=controls, options=options, delivery_blocked=bool(blocked),
        block_reasons=tuple(f'Critical check unavailable: {n}' for n in blocked))


def massing_preview_claim(label: str, count: int | None, basis: str) -> CapacityClaim:
    """A massing preview or assumption is always a concept, never a right."""
    return CapacityClaim(label, count, basis, CapacityClass.CONCEPT)


def approve_capacity(*_args, **_kwargs) -> CapacityClaim:
    """Screening cannot approve a capacity. Reserved for a later, reviewed gate."""
    raise ValueError('Screening cannot approve capacity; approval needs a separate reviewed gate')


def summarise(options: tuple[OptionResult, ...]) -> dict[str, int]:
    counts = {status.value: 0 for status in OptionStatus}
    for option in options:
        counts[option.status.value] += 1
    return counts

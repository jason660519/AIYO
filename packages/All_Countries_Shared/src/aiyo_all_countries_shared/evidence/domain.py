"""Domain model and rules for the G1 evidence screen.

A control is a planning or site condition (zoning, height, flood, ...). Each
control carries one or more findings, each tied to a dated source. The rules
turn findings into an assessment, then turn control assessments into an option
status. A missing or failing source is never treated as a confirmed absence of
risk (PRD MVP-03, MVP-04, MVP-05, MVP-06).
"""

from dataclasses import dataclass
from enum import StrEnum
import json
from hashlib import sha256


class EvidenceStatus(StrEnum):
    CONFIRMED = 'confirmed'              # clause or layer retrieved for the as-of date
    CONFIRMED_ABSENT = 'confirmed_absent'  # layer or clause checked, confirmed not mapped
    UNKNOWN = 'unknown'                  # source timed out or is unreachable
    SOURCE_ERROR = 'source_error'        # source returned an error we must not read as absence


class ControlStatus(StrEnum):
    CONSISTENT = 'consistent'
    CONFLICT = 'conflict'
    UNKNOWN = 'unknown'


class OptionStatus(StrEnum):
    WORTH_INVESTIGATING = 'worth_investigating'
    CONDITIONAL_ON_UNKNOWN = 'conditional_on_unknown'
    CONDITIONAL_ON_CONFLICT = 'conditional_on_conflict'
    LIKELY_EXCLUDED = 'likely_excluded'


class CapacityClass(StrEnum):
    CONCEPT = 'concept'      # an assumption or a massing preview, never a right
    VERIFIED = 'verified'    # recomputed from confirmed inputs
    APPROVED = 'approved'    # reserved: screening never produces this


UNAVAILABLE = (EvidenceStatus.UNKNOWN, EvidenceStatus.SOURCE_ERROR)


@dataclass(frozen=True)
class Source:
    source_id: str
    title: str
    clause: str
    effective_date: str   # ISO 8601 date, the version that applies
    retrieved_at: str     # ISO 8601 date, when the platform read it (as_of)
    url: str


@dataclass(frozen=True)
class Finding:
    source_id: str
    status: EvidenceStatus
    value: str = ''
    detail: str = ''


@dataclass(frozen=True)
class Control:
    name: str
    critical: bool
    findings: tuple[Finding, ...]


@dataclass(frozen=True)
class Option:
    name: str
    requires: tuple[str, ...]
    basis: str
    exclusion: str = ''  # when set, this option is excluded once its evidence is complete


@dataclass(frozen=True)
class ControlAssessment:
    name: str
    status: ControlStatus
    critical: bool
    detail: str
    sources: tuple[str, ...]


@dataclass(frozen=True)
class OptionResult:
    name: str
    status: OptionStatus
    basis: str
    evidence: tuple[str, ...]
    missing: tuple[str, ...]
    holding: tuple[str, ...]


@dataclass(frozen=True)
class ScreeningResult:
    jurisdiction: str
    purpose: str
    parcel_ids: tuple[str, ...]
    as_of: str
    controls: tuple[ControlAssessment, ...]
    options: tuple[OptionResult, ...]
    delivery_blocked: bool
    block_reasons: tuple[str, ...]

    @property
    def revision(self) -> str:
        data = {
            'jurisdiction': self.jurisdiction, 'purpose': self.purpose,
            'parcel_ids': list(self.parcel_ids), 'as_of': self.as_of,
            'controls': [[c.name, c.status, c.detail, list(c.sources)] for c in self.controls],
            'options': [[o.name, o.status, o.basis, list(o.evidence),
                         list(o.missing), list(o.holding)] for o in self.options],
        }
        return sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def assess_control(control: Control) -> ControlAssessment:
    """Classify a control without ever turning a failure into a confirmed absence."""
    sources = tuple(f.source_id for f in control.findings)
    confirmed = [f for f in control.findings if f.status is EvidenceStatus.CONFIRMED]
    absent = [f for f in control.findings if f.status is EvidenceStatus.CONFIRMED_ABSENT]
    values = {f.value for f in confirmed}
    if len(values) > 1:
        detail = 'Sources disagree: ' + ', '.join(
            f'{f.source_id}={f.value}' for f in sorted(confirmed, key=lambda x: x.source_id))
        return ControlAssessment(control.name, ControlStatus.CONFLICT, control.critical, detail, sources)
    if confirmed:
        return ControlAssessment(control.name, ControlStatus.CONSISTENT, control.critical,
                                 'Confirmed: ' + sorted(values)[0], sources)
    if absent:
        return ControlAssessment(control.name, ControlStatus.CONSISTENT, control.critical,
                                 'Confirmed not mapped', sources)
    failures = ', '.join(f'{f.source_id}:{f.status}' for f in control.findings)
    return ControlAssessment(control.name, ControlStatus.UNKNOWN, control.critical,
                             f'Unavailable ({failures})', sources)


def assess_option(option: Option, controls: dict[str, ControlAssessment]) -> OptionResult:
    """Status precedence: conflict Hold, then unknown, then exclusion, then investigate.

    Evidence must be complete before an option is excluded, so a missing check
    never becomes a silent exclusion.
    """
    holding = tuple(n for n in option.requires
                    if controls[n].status is ControlStatus.CONFLICT)
    missing = tuple(n for n in option.requires
                    if controls[n].status is ControlStatus.UNKNOWN)
    evidence = tuple(sorted({s for n in option.requires for s in controls[n].sources}))
    if holding:
        return OptionResult(option.name, OptionStatus.CONDITIONAL_ON_CONFLICT, option.basis,
                            evidence, missing, holding)
    if missing:
        return OptionResult(option.name, OptionStatus.CONDITIONAL_ON_UNKNOWN, option.basis,
                            evidence, missing, holding)
    if option.exclusion:
        return OptionResult(option.name, OptionStatus.LIKELY_EXCLUDED, option.exclusion,
                            evidence, missing, holding)
    return OptionResult(option.name, OptionStatus.WORTH_INVESTIGATING, option.basis,
                        evidence, missing, holding)

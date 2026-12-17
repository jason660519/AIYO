"""Domain model and validation for the DA baseline contract (`da-baseline.v1`).

A Baseline locks a dated set of planning instruments (LEP, DCP, SEPP, ADG,
SEARs, Reg) and their requirements (mandatory, conditional, optional or waived)
for one jurisdiction. Pure domain core: no filesystem, CLI, template or network
dependencies (Ports & Adapters standard).
"""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json
from typing import Protocol

VERSION = 'da-baseline.v1'
VALID_PATHWAYS = ('local_da', 'rsd', 'ssd')


class BaselineError(Exception):
    """Raised when a baseline payload is malformed or internally inconsistent."""


class RequiredLevel(str, Enum):
    MANDATORY = 'M'
    CONDITIONAL = 'C'
    OPTIONAL = 'O'
    WAIVED = 'W'


class InstrumentKind(str, Enum):
    LEP = 'LEP'
    DCP = 'DCP'
    SEPP = 'SEPP'
    ADG = 'ADG'
    SEARS = 'SEARS'
    REG = 'REG'


@dataclass(frozen=True)
class Instrument:
    id: str
    kind: InstrumentKind
    name: str
    version_label: str
    source_ref: str

    def as_dict(self) -> dict:
        return {
            'id': self.id,
            'kind': self.kind.value,
            'name': self.name,
            'version_label': self.version_label,
            'source_ref': self.source_ref,
        }


@dataclass(frozen=True)
class Applicability:
    pathways: tuple[str, ...]
    trigger: str | None = None

    def as_dict(self) -> dict:
        data: dict[str, object] = {'pathways': list(self.pathways)}
        if self.trigger is not None:
            data['trigger'] = self.trigger
        return data


@dataclass(frozen=True)
class Requirement:
    id: str
    instrument_id: str
    clause: str
    text: str
    applicability: Applicability
    required_level: RequiredLevel
    evidence_expected: tuple[str, ...]
    doc_category: str = 'compliance'
    doc_title_zh: str = ''
    doc_title_en: str = ''

    def as_dict(self) -> dict:
        return {
            'id': self.id,
            'instrument_id': self.instrument_id,
            'clause': self.clause,
            'text': self.text,
            'applicability': self.applicability.as_dict(),
            'required_level': self.required_level.value,
            'evidence_expected': list(self.evidence_expected),
            'doc_category': self.doc_category,
            'doc_title_zh': self.doc_title_zh,
            'doc_title_en': self.doc_title_en,
        }


@dataclass(frozen=True)
class Baseline:
    version: str
    jurisdiction: str
    pathway_scope: tuple[str, ...]
    as_of: str
    instruments: tuple[Instrument, ...]
    requirements: tuple[Requirement, ...]
    lodgement_year: int | None = None

    def as_dict(self) -> dict:
        data: dict[str, object] = {
            'version': self.version,
            'jurisdiction': self.jurisdiction,
            'pathway_scope': list(self.pathway_scope),
            'as_of': self.as_of,
            'instruments': [inst.as_dict() for inst in self.instruments],
            'requirements': [req.as_dict() for req in self.requirements],
        }
        if self.lodgement_year is not None:
            data['lodgement_year'] = self.lodgement_year
        return data

    @property
    def revision(self) -> str:
        canonical = json.dumps(self.as_dict(), sort_keys=True, separators=(',', ':'))
        return sha256(canonical.encode('utf-8')).hexdigest()

    def instrument_by_id(self, instrument_id: str) -> Instrument | None:
        for inst in self.instruments:
            if inst.id == instrument_id:
                return inst
        return None


class BaselineSource(Protocol):
    """Output port for loading a version-locked Baseline."""

    def load(self, jurisdiction: str, as_of: str) -> Baseline: ...


def _non_empty_str(raw: dict, key: str, context: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise BaselineError(f'{context} requires a non-empty string for {key!r}')
    return value.strip()


def _optional_str(raw: dict, key: str, default: str, context: str) -> str:
    if key not in raw or raw[key] is None:
        return default
    value = raw[key]
    if not isinstance(value, str):
        raise BaselineError(f'{context} field {key!r} must be a string')
    return value.strip()


def _pathways(raw: object, context: str) -> tuple[str, ...]:
    if not isinstance(raw, (list, tuple)) or not raw:
        raise BaselineError(f'{context} must be a non-empty list of pathways')
    seen: set[str] = set()
    result: list[str] = []
    for item in raw:
        if not isinstance(item, str) or item not in VALID_PATHWAYS:
            raise BaselineError(
                f'{context} has invalid pathway {item!r}; expected one of {VALID_PATHWAYS}'
            )
        if item in seen:
            raise BaselineError(f'{context} has duplicate pathway {item!r}')
        seen.add(item)
        result.append(item)
    return tuple(result)


def _instrument(raw: object) -> Instrument:
    if not isinstance(raw, dict):
        raise BaselineError('Instrument must be a JSON object')
    inst_id = _non_empty_str(raw, 'id', 'Instrument')
    kind_raw = raw.get('kind')
    if not isinstance(kind_raw, str):
        raise BaselineError(f'Instrument {inst_id!r} requires a valid kind')
    try:
        kind = InstrumentKind(kind_raw)
    except ValueError as error:
        raise BaselineError(
            f'Instrument {inst_id!r} has invalid kind {kind_raw!r}'
        ) from error
    return Instrument(
        id=inst_id,
        kind=kind,
        name=_non_empty_str(raw, 'name', f'Instrument {inst_id!r}'),
        version_label=_non_empty_str(raw, 'version_label', f'Instrument {inst_id!r}'),
        source_ref=_non_empty_str(raw, 'source_ref', f'Instrument {inst_id!r}'),
    )


def _applicability(raw: object, req_id: str) -> Applicability:
    if not isinstance(raw, dict):
        raise BaselineError(f'Requirement {req_id!r} applicability must be a JSON object')
    pathways = _pathways(raw.get('pathways'), f'Requirement {req_id!r} applicability.pathways')
    trigger_raw = raw.get('trigger')
    trigger: str | None
    if trigger_raw is None:
        trigger = None
    elif isinstance(trigger_raw, str) and trigger_raw.strip():
        trigger = trigger_raw.strip()
    else:
        raise BaselineError(
            f'Requirement {req_id!r} applicability.trigger must be a non-empty string or null'
        )
    return Applicability(pathways=pathways, trigger=trigger)


def _evidence_expected(raw: object, req_id: str) -> tuple[str, ...]:
    if raw is None:
        return ()
    if not isinstance(raw, (list, tuple)):
        raise BaselineError(f'Requirement {req_id!r} evidence_expected must be a list of strings')
    items: list[str] = []
    for entry in raw:
        if not isinstance(entry, str) or not entry.strip():
            raise BaselineError(
                f'Requirement {req_id!r} evidence_expected entries must be non-empty strings'
            )
        items.append(entry.strip())
    return tuple(items)


def _requirement(raw: object, instrument_ids: set[str]) -> Requirement:
    if not isinstance(raw, dict):
        raise BaselineError('Requirement must be a JSON object')
    req_id = _non_empty_str(raw, 'id', 'Requirement')
    instrument_id = _non_empty_str(raw, 'instrument_id', f'Requirement {req_id!r}')
    if instrument_id not in instrument_ids:
        raise BaselineError(
            f'Requirement {req_id!r} references unknown instrument {instrument_id!r}'
        )
    level_raw = raw.get('required_level')
    if not isinstance(level_raw, str):
        raise BaselineError(f'Requirement {req_id!r} requires a valid required_level')
    try:
        required_level = RequiredLevel(level_raw)
    except ValueError as error:
        raise BaselineError(
            f'Requirement {req_id!r} has invalid required_level {level_raw!r}'
        ) from error
    doc_category = _optional_str(raw, 'doc_category', 'compliance', f'Requirement {req_id!r}')
    if not doc_category:
        raise BaselineError(f'Requirement {req_id!r} doc_category must be non-empty')
    return Requirement(
        id=req_id,
        instrument_id=instrument_id,
        clause=_non_empty_str(raw, 'clause', f'Requirement {req_id!r}'),
        text=_non_empty_str(raw, 'text', f'Requirement {req_id!r}'),
        applicability=_applicability(raw.get('applicability'), req_id),
        required_level=required_level,
        evidence_expected=_evidence_expected(raw.get('evidence_expected'), req_id),
        doc_category=doc_category,
        doc_title_zh=_optional_str(raw, 'doc_title_zh', '', f'Requirement {req_id!r}'),
        doc_title_en=_optional_str(raw, 'doc_title_en', '', f'Requirement {req_id!r}'),
    )


def baseline_from_dict(data: dict) -> Baseline:
    """Validate and construct a version-locked `da-baseline.v1` object."""
    if not isinstance(data, dict):
        raise BaselineError('Baseline must be a JSON object')
    version = data.get('version')
    if version != VERSION:
        raise BaselineError(f'Unsupported baseline version {version!r}; expected {VERSION!r}')

    jurisdiction = _non_empty_str(data, 'jurisdiction', 'Baseline')
    pathway_scope = _pathways(data.get('pathway_scope'), 'Baseline pathway_scope')
    as_of = _non_empty_str(data, 'as_of', 'Baseline')

    lodgement_year_raw = data.get('lodgement_year')
    lodgement_year: int | None
    if lodgement_year_raw is None:
        lodgement_year = None
    elif isinstance(lodgement_year_raw, bool) or not isinstance(lodgement_year_raw, int):
        raise BaselineError("Baseline field 'lodgement_year' must be an integer or null")
    elif lodgement_year_raw <= 0:
        raise BaselineError("Baseline field 'lodgement_year' must be positive")
    else:
        lodgement_year = lodgement_year_raw

    raw_instruments = data.get('instruments')
    if not isinstance(raw_instruments, (list, tuple)):
        raise BaselineError("Baseline requires 'instruments' as a list")
    instruments: list[Instrument] = []
    instrument_ids: set[str] = set()
    for raw_inst in raw_instruments:
        inst = _instrument(raw_inst)
        if inst.id in instrument_ids:
            raise BaselineError(f'Duplicate instrument id {inst.id!r}')
        instrument_ids.add(inst.id)
        instruments.append(inst)

    raw_requirements = data.get('requirements')
    if not isinstance(raw_requirements, (list, tuple)):
        raise BaselineError("Baseline requires 'requirements' as a list")
    requirements: list[Requirement] = []
    requirement_ids: set[str] = set()
    for raw_req in raw_requirements:
        req = _requirement(raw_req, instrument_ids)
        if req.id in requirement_ids:
            raise BaselineError(f'Duplicate requirement id {req.id!r}')
        requirement_ids.add(req.id)
        requirements.append(req)

    return Baseline(
        version=VERSION,
        jurisdiction=jurisdiction,
        pathway_scope=pathway_scope,
        as_of=as_of,
        instruments=tuple(instruments),
        requirements=tuple(requirements),
        lodgement_year=lodgement_year,
    )


def select_requirements(
    baseline: Baseline,
    pathway: str,
    active_triggers: Collection[str] = frozenset(),
) -> tuple[Requirement, ...]:
    """Select applicable M, triggered C, and W requirements for one pathway."""
    if pathway not in VALID_PATHWAYS:
        raise BaselineError(
            f'Invalid pathway {pathway!r}; expected one of {VALID_PATHWAYS}'
        )
    triggers = frozenset(active_triggers)
    selected: list[Requirement] = []
    for req in baseline.requirements:
        if pathway not in req.applicability.pathways:
            continue
        if req.required_level is RequiredLevel.MANDATORY:
            selected.append(req)
        elif req.required_level is RequiredLevel.CONDITIONAL:
            if req.applicability.trigger is None or req.applicability.trigger in triggers:
                selected.append(req)
        elif req.required_level is RequiredLevel.WAIVED:
            selected.append(req)
    return tuple(selected)


def is_dual_track(baseline: Baseline, current_year: int) -> bool:
    """Return True when the baseline's lodgement year differs from `current_year`."""
    return baseline.lodgement_year is not None and baseline.lodgement_year != current_year

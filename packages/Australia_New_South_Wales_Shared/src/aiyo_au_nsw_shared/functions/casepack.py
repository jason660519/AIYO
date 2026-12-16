"""Load and validate one local NSW case pack.

A case pack is a single JSON file that captures one parcel's dated evidence: the
jurisdiction, the address and parcel list, and every control finding and
candidate option, each tied to a source with an effective date, a retrieval date
and a URL. Packs are produced from the official downloads recorded in the data
rules (database 05, sections 8.6 and 8.7) and stay local. A pack never replaces a
section 10.7 certificate or a planner's advice.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
import math
import json
from pathlib import Path

from aiyo_all_countries_shared.intake.domain import Address, Jurisdiction, Parcel
from aiyo_all_countries_shared.evidence.domain import Control, EvidenceStatus, Finding, Option, Source

VERSION = 'nsw-casepack.v1'
VERSION_V2 = 'nsw-casepack.v2'
SUPPORTED_VERSIONS = (VERSION, VERSION_V2)
VALID_PATHWAYS = ('local_da', 'rsd', 'ssd', 'tbc')


class CasePackError(Exception):
    """Raised when a case pack is missing, malformed or internally inconsistent."""


@dataclass(frozen=True)
class Provenance:
    data_source: str
    verification: str
    release_ready: bool
    note: str = ''

    def as_dict(self) -> dict:
        data = {'data_source': self.data_source, 'verification': self.verification,
                'release_ready': self.release_ready}
        if self.note:
            data['note'] = self.note
        return data


@dataclass(frozen=True)
class Proposal:
    """Proposal-level parameters introduced in nsw-casepack.v2 (ADR-002).

    Missing numeric values remain ``None`` and must be rendered as ``TBC`` by
    downstream consumers rather than fabricated.
    """

    height_m: float | None = None
    storeys: int | None = None
    fsr: float | None = None
    dwellings: int | None = None
    parking: int | None = None
    civ_aud: float | None = None
    edc_aud: float | None = None
    building_type: str = ''
    affordable_ratio: float | None = None
    region: str = ''
    category: str = ''
    ministerial_ssd: bool = False

    submitted_on: str | None = None
    submission_year: int | None = None
    is_modification: bool = False
    original_submitted_on: str | None = None
    residential_civ_aud: float | None = None
    non_residential_civ_aud: float | None = None
    residential_edc_aud: float | None = None
    non_residential_edc_aud: float | None = None
    edc_excludes_gst: bool | None = None
    civ_qs_ref: str | None = None
    edc_qs_ref: str | None = None
    residential_civ_qs_ref: str | None = None
    residential_edc_qs_ref: str | None = None
    infill_applicable: bool | None = None
    permissible: bool | None = None

    def __post_init__(self):
        for field in ('submitted_on', 'original_submitted_on'):
            raw = getattr(self, field)
            if raw is not None:
                try:
                    if date.fromisoformat(raw).isoformat() != raw:
                        raise ValueError
                except (ValueError, TypeError) as exc:
                    raise CasePackError(f'Expected YYYY-MM-DD in {field}') from exc
        year = self.submission_year
        if year is not None and (type(year) is not int or not 1900 <= year <= 9999
                                 or self.submitted_on and int(self.submitted_on[:4]) != year):
            raise CasePackError('Invalid or contradictory submission year')
        if self.original_submitted_on and (not self.is_modification or
                self.submitted_on and self.original_submitted_on > self.submitted_on):
            raise CasePackError('Invalid original application date')
        if type(self.is_modification) is not bool:
            raise CasePackError('Invalid modification flag')
        for flag in (self.edc_excludes_gst, self.infill_applicable, self.permissible):
            if flag is not None and type(flag) is not bool:
                raise CasePackError('Expected boolean or null for cost evidence')
        for ref in (self.civ_qs_ref, self.edc_qs_ref, self.residential_civ_qs_ref, self.residential_edc_qs_ref):
            if ref is not None and (not isinstance(ref, str) or not ref.strip()
                                    or ref.strip().lower() in ('tbc', 'unknown')):
                raise CasePackError('Expected a cost report reference')
        for kind in ('civ_aud', 'edc_aud'):
            total = getattr(self, kind)
            parts = [getattr(self, prefix + kind) for prefix in ('residential_', 'non_residential_')]
            for amount in [total, *parts]:
                if amount is not None and (type(amount) not in (int, float)
                                           or not math.isfinite(amount) or amount < 0):
                    raise CasePackError(f'Invalid {kind} amount')
            # Shared costs can be unallocated. Never infer a component by subtraction.
            if total is not None and sum(value or 0 for value in parts) > total + 0.000001:
                raise CasePackError(f'Components exceed total {kind}')

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class CasePack:
    version: str
    jurisdiction: Jurisdiction
    address: Address
    as_of: str
    sources: dict[str, Source]
    controls: tuple[Control, ...]
    options: tuple[Option, ...]
    provenance: Provenance
    proposal: Proposal | None = None
    pathway: str | None = None


def _required(data: dict, key: str) -> object:
    if key not in data:
        raise CasePackError(f'Case pack is missing {key!r}')
    return data[key]


def _source(raw: dict) -> Source:
    missing = [k for k in ('source_id', 'title', 'clause', 'effective_date',
                           'retrieved_at', 'url') if k not in raw]
    if missing:
        raise CasePackError(f'Source is missing {missing}')
    return Source(raw['source_id'], raw['title'], raw['clause'],
                  raw['effective_date'], raw['retrieved_at'], raw['url'])


def _finding(raw: dict, sources: dict) -> Finding:
    source_id = raw.get('source_id', '')
    if source_id not in sources:
        raise CasePackError(f'Finding references unknown source {source_id!r}')
    try:
        status = EvidenceStatus(raw['status'])
    except KeyError as error:
        raise CasePackError(f'Finding is missing a status: {raw!r}') from error
    except ValueError as error:
        raise CasePackError(f'Finding has an invalid status: {raw!r}') from error
    return Finding(source_id, status, raw.get('value', ''), raw.get('detail', ''))


def _control(raw: dict, sources: dict) -> Control:
    findings = tuple(_finding(f, sources) for f in raw.get('findings', ()))
    if not findings:
        raise CasePackError(f'Control {raw.get("name")!r} has no findings')
    return Control(raw['name'], bool(raw.get('critical', False)), findings)


def _option(raw: dict, names: set[str]) -> Option:
    requires = tuple(raw.get('requires', ()))
    unknown = sorted(n for n in requires if n not in names)
    if unknown:
        raise CasePackError(f'Option {raw.get("name")!r} requires unknown controls {unknown}')
    if not requires:
        raise CasePackError(f'Option {raw.get("name")!r} requires no control')
    return Option(raw['name'], requires, raw['basis'], raw.get('exclusion', ''))


def _optional_float(raw: dict, key: str, *, maximum: float | None = None) -> float | None:
    value = raw.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CasePackError(f'Proposal field {key!r} must be a number or null')
    result = float(value)
    if not math.isfinite(result) or result < 0:
        raise CasePackError(f'Proposal field {key!r} must be non-negative')
    if maximum is not None and result > maximum:
        raise CasePackError(f'Proposal field {key!r} must be <= {maximum}')
    return result


def _optional_int(raw: dict, key: str) -> int | None:
    value = raw.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        raise CasePackError(f'Proposal field {key!r} must be an integer or null')
    if value < 0:
        raise CasePackError(f'Proposal field {key!r} must be non-negative')
    return value


def _proposal(raw: object) -> Proposal:
    if not isinstance(raw, dict):
        raise CasePackError('Proposal must be a JSON object')
    ministerial = raw.get('ministerial_ssd', False)
    if not isinstance(ministerial, bool):
        raise CasePackError("Proposal field 'ministerial_ssd' must be a boolean")
    for text_key in ('building_type', 'region', 'category'):
        if text_key in raw and not isinstance(raw[text_key], str):
            raise CasePackError(f'Proposal field {text_key!r} must be a string')
    return Proposal(
        height_m=_optional_float(raw, 'height_m'),
        storeys=_optional_int(raw, 'storeys'),
        fsr=_optional_float(raw, 'fsr'),
        dwellings=_optional_int(raw, 'dwellings'),
        parking=_optional_int(raw, 'parking'),
        civ_aud=_optional_float(raw, 'civ_aud'),
        edc_aud=_optional_float(raw, 'edc_aud'),
        building_type=raw.get('building_type', ''),
        affordable_ratio=_optional_float(raw, 'affordable_ratio', maximum=1.0),
        region=raw.get('region', ''),
        category=raw.get('category', ''),
        ministerial_ssd=ministerial,
        submitted_on=raw.get('submitted_on'),
        submission_year=raw.get('submission_year'),
        is_modification=raw.get('is_modification', False),
        original_submitted_on=raw.get('original_submitted_on'),
        residential_civ_aud=_optional_float(raw, 'residential_civ_aud'),
        non_residential_civ_aud=_optional_float(raw, 'non_residential_civ_aud'),
        residential_edc_aud=_optional_float(raw, 'residential_edc_aud'),
        non_residential_edc_aud=_optional_float(raw, 'non_residential_edc_aud'),
        edc_excludes_gst=raw.get('edc_excludes_gst'),
        civ_qs_ref=raw.get('civ_qs_ref'),
        edc_qs_ref=raw.get('edc_qs_ref'),
        residential_edc_qs_ref=raw.get('residential_edc_qs_ref'),
        residential_civ_qs_ref=raw.get('residential_civ_qs_ref'),
        infill_applicable=raw.get('infill_applicable'),
        permissible=raw.get('permissible'),
    )


def _pathway(raw: object) -> str:
    if not isinstance(raw, str) or raw not in VALID_PATHWAYS:
        raise CasePackError(f'Invalid pathway {raw!r}; expected one of {VALID_PATHWAYS}')
    return raw


def casepack_from_dict(data: dict, *, allowed_versions: tuple[str, ...] = SUPPORTED_VERSIONS) -> CasePack:
    if not isinstance(data, dict):
        raise CasePackError('Case pack must be a JSON object')
    version = data.get('version')
    if version not in SUPPORTED_VERSIONS or version not in allowed_versions:
        raise CasePackError(f'Unsupported case pack version {version!r}')

    jur = _required(data, 'jurisdiction')
    jurisdiction = Jurisdiction(jur['code'], bool(jur['supported']), jur.get('reason', ''))

    address_raw = _required(data, 'address')
    parcels = tuple(Parcel(pid, jurisdiction) for pid in address_raw['parcels'])
    if not parcels:
        raise CasePackError('Case pack address has no parcels')
    address = Address(address_raw['canonical'], address_raw['source'], parcels)

    sources = {s['source_id']: _source(s) for s in data.get('sources', ())}
    controls = tuple(_control(c, sources) for c in data.get('controls', ()))
    names = {c.name for c in controls}
    options = tuple(_option(o, names) for o in data.get('options', ()))

    prov = _required(data, 'provenance')
    provenance = Provenance(prov['data_source'], prov['verification'],
                            bool(prov['release_ready']), prov.get('note', ''))

    proposal: Proposal | None = None
    pathway: str | None = None
    if version == VERSION_V2:
        proposal = _proposal(_required(data, 'proposal'))
        pathway = _pathway(_required(data, 'pathway'))

    return CasePack(version, jurisdiction, address, _required(data, 'as_of'),
                    sources, controls, options, provenance, proposal, pathway)


def load_casepack(path, *, allowed_versions: tuple[str, ...] = SUPPORTED_VERSIONS) -> CasePack:
    path = Path(path)
    if not path.is_file():
        raise CasePackError(f'Case pack not found: {path}')
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (ValueError, OSError) as error:
        raise CasePackError(f'Case pack is unreadable: {error}') from error
    return casepack_from_dict(data, allowed_versions=allowed_versions)

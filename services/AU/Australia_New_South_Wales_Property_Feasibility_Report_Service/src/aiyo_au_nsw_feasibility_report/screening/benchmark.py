"""Deterministic benchmark and PRD §8 release-gate evaluator for G1 screening.

Compares screening results against reference judgements (either historical
backtest ground truth or independent planner blind-test judgements). Keeps all
validation manual and dependency-free per the Ports & Adapters standard.

Historical backtest runs are strictly non-qualifying for commercial release:
``mode='backtest'`` always sets ``prd_s8_eligible = False`` with an explicit
release blocker because PRD §8 requires an independent planner blind test.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from aiyo_all_countries_shared.evidence.domain import ControlStatus, OptionStatus, ScreeningResult

VALID_MODES = ('backtest', 'blind_test')
VALID_CONTROL_STATUSES = tuple(s.value for s in ControlStatus)
VALID_OPTION_STATUSES = tuple(s.value for s in OptionStatus)
DEFAULT_REQUIRED_SCENARIOS = ('strata', 'flood', 'heritage')


class BenchmarkError(Exception):
    """Raised when benchmark inputs, reference cases or actual results are invalid."""


@dataclass(frozen=True)
class ExpectedControl:
    name: str
    expected_status: str
    critical: bool = False


@dataclass(frozen=True)
class ExpectedOption:
    name: str
    expected_status: str


@dataclass(frozen=True)
class BenchmarkCase:
    case_id: str
    parcel_ids: tuple[str, ...]
    scenario_tags: tuple[str, ...]
    expected_controls: tuple[ExpectedControl, ...]
    expected_options: tuple[ExpectedOption, ...]
    expected_delivery_blocked: bool | None = None
    address: str = ''
    account_id: str | None = None


@dataclass(frozen=True)
class CaseEvaluation:
    case_id: str
    matched_items: int
    total_items: int
    unknown_items: int
    critical_limit_misses: int
    parcel_mismatch: bool
    cross_account_leak: bool
    discrepancies: tuple[str, ...]

    def as_dict(self) -> dict:
        return {
            'case_id': self.case_id,
            'matched_items': self.matched_items,
            'total_items': self.total_items,
            'unknown_items': self.unknown_items,
            'critical_limit_misses': self.critical_limit_misses,
            'parcel_mismatch': self.parcel_mismatch,
            'cross_account_leak': self.cross_account_leak,
            'discrepancies': list(self.discrepancies),
        }


@dataclass(frozen=True)
class BenchmarkReport:
    mode: str
    sample_size: int
    unique_addresses: int
    total_items: int
    matched_items: int
    agreement_rate: float
    unknown_items: int
    unknown_rate: float
    critical_limit_misses: int
    parcel_mismatches: int
    cross_account_leaks: int
    covered_scenarios: tuple[str, ...]
    prd_s8_eligible: bool
    release_blockers: tuple[str, ...]
    cases: tuple[CaseEvaluation, ...]

    def as_dict(self) -> dict:
        return {
            'mode': self.mode,
            'sample_size': self.sample_size,
            'unique_addresses': self.unique_addresses,
            'total_items': self.total_items,
            'matched_items': self.matched_items,
            'agreement_rate': self.agreement_rate,
            'unknown_items': self.unknown_items,
            'unknown_rate': self.unknown_rate,
            'critical_limit_misses': self.critical_limit_misses,
            'parcel_mismatches': self.parcel_mismatches,
            'cross_account_leaks': self.cross_account_leaks,
            'covered_scenarios': list(self.covered_scenarios),
            'prd_s8_eligible': self.prd_s8_eligible,
            'release_blockers': list(self.release_blockers),
            'cases': [c.as_dict() for c in self.cases],
        }


def _non_empty_str(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise BenchmarkError(f'{label} must be a non-empty string')
    return value.strip()


def _validate_case(case: object) -> None:
    if not isinstance(case, BenchmarkCase):
        raise BenchmarkError(f'Expected BenchmarkCase, got {type(case).__name__}')
    _non_empty_str(case.case_id, 'case_id')
    if not isinstance(case.parcel_ids, tuple) or not case.parcel_ids:
        raise BenchmarkError(f'Case {case.case_id!r} must have at least one parcel_id')
    for pid in case.parcel_ids:
        _non_empty_str(pid, f'case {case.case_id!r} parcel_id')
    if not isinstance(case.scenario_tags, tuple):
        raise BenchmarkError(f'Case {case.case_id!r} scenario_tags must be a tuple')
    for tag in case.scenario_tags:
        _non_empty_str(tag, f'case {case.case_id!r} scenario_tag')
    if not isinstance(case.expected_controls, tuple):
        raise BenchmarkError(f'Case {case.case_id!r} expected_controls must be a tuple')
    seen_controls: set[str] = set()
    for ctrl in case.expected_controls:
        if not isinstance(ctrl, ExpectedControl):
            raise BenchmarkError(f'Case {case.case_id!r} expected_controls must contain ExpectedControl')
        name = _non_empty_str(ctrl.name, f'case {case.case_id!r} expected control name')
        if name in seen_controls:
            raise BenchmarkError(f'Case {case.case_id!r} has duplicate expected control {name!r}')
        seen_controls.add(name)
        if not isinstance(ctrl.expected_status, str) or ctrl.expected_status not in VALID_CONTROL_STATUSES:
            raise BenchmarkError(
                f'Case {case.case_id!r} control {name!r} has invalid expected_status {ctrl.expected_status!r}; '
                f'expected one of {VALID_CONTROL_STATUSES}'
            )
        if not isinstance(ctrl.critical, bool):
            raise BenchmarkError(f'Case {case.case_id!r} control {name!r} critical must be a bool')
    if not isinstance(case.expected_options, tuple):
        raise BenchmarkError(f'Case {case.case_id!r} expected_options must be a tuple')
    seen_options: set[str] = set()
    for opt in case.expected_options:
        if not isinstance(opt, ExpectedOption):
            raise BenchmarkError(f'Case {case.case_id!r} expected_options must contain ExpectedOption')
        name = _non_empty_str(opt.name, f'case {case.case_id!r} expected option name')
        if name in seen_options:
            raise BenchmarkError(f'Case {case.case_id!r} has duplicate expected option {name!r}')
        seen_options.add(name)
        if not isinstance(opt.expected_status, str) or opt.expected_status not in VALID_OPTION_STATUSES:
            raise BenchmarkError(
                f'Case {case.case_id!r} option {name!r} has invalid expected_status {opt.expected_status!r}; '
                f'expected one of {VALID_OPTION_STATUSES}'
            )
    if case.expected_delivery_blocked is not None and not isinstance(case.expected_delivery_blocked, bool):
        raise BenchmarkError(f'Case {case.case_id!r} expected_delivery_blocked must be a bool or None')
    if not isinstance(case.address, str):
        raise BenchmarkError(f'Case {case.case_id!r} address must be a string')
    if case.account_id is not None:
        _non_empty_str(case.account_id, f'case {case.case_id!r} account_id')
    if not case.expected_controls and not case.expected_options and case.expected_delivery_blocked is None:
        raise BenchmarkError(f'Case {case.case_id!r} must specify at least one expected control, option or block state')


def _extract_actual(case_id: str, raw: object) -> tuple[set[str], dict[str, str], dict[str, str], bool | None, bool, str | None]:
    """Normalize a ScreeningResult or dict payload into comparable primitives."""
    if isinstance(raw, ScreeningResult):
        parcels = {p.strip() for p in raw.parcel_ids}
        controls = {c.name: str(c.status) for c in raw.controls}
        options = {o.name: str(o.status) for o in raw.options}
        return parcels, controls, options, raw.delivery_blocked, False, None

    if not isinstance(raw, Mapping):
        raise BenchmarkError(f'Actual result for case {case_id!r} must be a mapping or ScreeningResult')

    has_parcel_ids = 'parcel_ids' in raw
    has_parcels = 'parcels' in raw
    if not has_parcel_ids and not has_parcels:
        raise BenchmarkError(f'Actual result for case {case_id!r} is missing parcel_ids / parcels')
    raw_parcels = raw['parcel_ids'] if has_parcel_ids else raw['parcels']
    if isinstance(raw_parcels, (str, bytes)) or not isinstance(raw_parcels, Sequence):
        raise BenchmarkError(f'Actual result for case {case_id!r} parcels must be a sequence of strings')
    parcels: set[str] = set()
    for pid in raw_parcels:
        parcels.add(_non_empty_str(pid, f'actual {case_id!r} parcel'))
    if has_parcel_ids and has_parcels:
        alt = raw['parcels']
        if isinstance(alt, (str, bytes)) or not isinstance(alt, Sequence):
            raise BenchmarkError(f'Actual result for case {case_id!r} parcels must be a sequence of strings')
        alt_set = {_non_empty_str(pid, f'actual {case_id!r} parcel') for pid in alt}
        if alt_set != parcels:
            raise BenchmarkError(f'Actual result for case {case_id!r} has conflicting parcel_ids and parcels')

    raw_controls = raw.get('controls', ())
    if isinstance(raw_controls, (str, bytes)) or not isinstance(raw_controls, Sequence):
        raise BenchmarkError(f'Actual result for case {case_id!r} controls must be a sequence')
    controls: dict[str, str] = {}
    for entry in raw_controls:
        if not isinstance(entry, Mapping):
            raise BenchmarkError(f'Actual control entry for case {case_id!r} must be a mapping')
        name = _non_empty_str(entry.get('name'), f'actual {case_id!r} control name')
        status_val = entry.get('status')
        if isinstance(status_val, ControlStatus):
            status_str = status_val.value
        elif isinstance(status_val, str) and status_val in VALID_CONTROL_STATUSES:
            status_str = status_val
        else:
            raise BenchmarkError(f'Actual control {name!r} in case {case_id!r} has invalid status {status_val!r}')
        controls[name] = status_str

    raw_options = raw.get('options', ())
    if isinstance(raw_options, (str, bytes)) or not isinstance(raw_options, Sequence):
        raise BenchmarkError(f'Actual result for case {case_id!r} options must be a sequence')
    options: dict[str, str] = {}
    for entry in raw_options:
        if not isinstance(entry, Mapping):
            raise BenchmarkError(f'Actual option entry for case {case_id!r} must be a mapping')
        name = _non_empty_str(entry.get('name'), f'actual {case_id!r} option name')
        status_val = entry.get('status')
        if isinstance(status_val, OptionStatus):
            status_str = status_val.value
        elif isinstance(status_val, str) and status_val in VALID_OPTION_STATUSES:
            status_str = status_val
        else:
            raise BenchmarkError(f'Actual option {name!r} in case {case_id!r} has invalid status {status_val!r}')
        options[name] = status_str

    delivery_blocked: bool | None = None
    if 'delivery_blocked' in raw:
        if not isinstance(raw['delivery_blocked'], bool):
            raise BenchmarkError(f'Actual result for case {case_id!r} delivery_blocked must be a bool')
        delivery_blocked = raw['delivery_blocked']

    cross_account_leak = False
    if 'cross_account_leak' in raw:
        if not isinstance(raw['cross_account_leak'], bool):
            raise BenchmarkError(f'Actual result for case {case_id!r} cross_account_leak must be a bool')
        cross_account_leak = raw['cross_account_leak']

    actual_account_id: str | None = None
    if 'account_id' in raw and raw['account_id'] is not None:
        actual_account_id = _non_empty_str(raw['account_id'], f'actual {case_id!r} account_id')

    return parcels, controls, options, delivery_blocked, cross_account_leak, actual_account_id


def _address_key(case: BenchmarkCase) -> tuple[str, ...]:
    if case.address.strip():
        return ('address', ' '.join(case.address.split()).casefold())
    return ('parcels',) + tuple(sorted(p.strip().casefold() for p in case.parcel_ids))


def evaluate_benchmark(
    cases: Sequence[BenchmarkCase],
    actual_results_by_case_id: Mapping[str, object],
    *,
    mode: str = 'backtest',
    min_agreement: float = 0.95,
    min_addresses: int = 10,
    required_scenarios: Sequence[str] = DEFAULT_REQUIRED_SCENARIOS,
) -> BenchmarkReport:
    """Evaluate screening outputs against reference judgements and PRD §8 gates."""
    if not isinstance(mode, str) or mode not in VALID_MODES:
        raise BenchmarkError(f'Invalid mode {mode!r}; expected one of {VALID_MODES}')
    if isinstance(min_agreement, bool) or not isinstance(min_agreement, (int, float)):
        raise BenchmarkError('min_agreement must be a number between 0.0 and 1.0')
    min_agreement_f = float(min_agreement)
    if min_agreement_f < 0.0 or min_agreement_f > 1.0:
        raise BenchmarkError('min_agreement must be between 0.0 and 1.0')
    if isinstance(min_addresses, bool) or not isinstance(min_addresses, int) or min_addresses < 1:
        raise BenchmarkError('min_addresses must be an integer >= 1')
    if isinstance(required_scenarios, (str, bytes)) or not isinstance(required_scenarios, Sequence):
        raise BenchmarkError('required_scenarios must be a sequence of strings')
    norm_required: list[str] = []
    for scenario in required_scenarios:
        norm_required.append(_non_empty_str(scenario, 'required_scenario'))

    if isinstance(cases, (str, bytes)) or not isinstance(cases, Sequence) or not cases:
        raise BenchmarkError('cases must be a non-empty sequence of BenchmarkCase')
    if not isinstance(actual_results_by_case_id, Mapping):
        raise BenchmarkError('actual_results_by_case_id must be a mapping')

    seen_ids: set[str] = set()
    for case in cases:
        _validate_case(case)
        if case.case_id in seen_ids:
            raise BenchmarkError(f'Duplicate case_id {case.case_id!r}')
        seen_ids.add(case.case_id)
        if case.case_id not in actual_results_by_case_id:
            raise BenchmarkError(f'Missing actual result for case {case.case_id!r}')

    evaluations: list[CaseEvaluation] = []
    address_keys: set[tuple[str, ...]] = set()
    covered_map: dict[str, str] = {}

    total_items = 0
    matched_items = 0
    unknown_items = 0
    critical_limit_misses = 0
    parcel_mismatches = 0
    cross_account_leaks = 0

    for case in cases:
        address_keys.add(_address_key(case))
        for tag in case.scenario_tags:
            folded = tag.strip().casefold()
            covered_map.setdefault(folded, tag.strip())

        actual_parcels, actual_controls, actual_options, actual_blocked, leak_flag, actual_account = (
            _extract_actual(case.case_id, actual_results_by_case_id[case.case_id])
        )
        expected_parcels = {p.strip() for p in case.parcel_ids}
        parcel_mismatch = actual_parcels != expected_parcels

        account_mismatch = (
            case.account_id is not None
            and actual_account is not None
            and actual_account != case.account_id.strip()
        )
        cross_account_leak = leak_flag or account_mismatch

        case_matched = 0
        case_total = 0
        case_unknown = 0
        case_critical_misses = 0
        discrepancies: list[str] = []

        if parcel_mismatch:
            discrepancies.append(
                f'parcel_mismatch: expected={sorted(expected_parcels)} actual={sorted(actual_parcels)}'
            )
        if cross_account_leak:
            discrepancies.append('cross_account_leak: actual result exposed or crossed account boundary')

        for exp_ctrl in case.expected_controls:
            case_total += 1
            actual_status = actual_controls.get(exp_ctrl.name)
            if actual_status is None:
                discrepancies.append(
                    f'control {exp_ctrl.name!r}: expected={exp_ctrl.expected_status!r} actual=MISSING'
                )
                if exp_ctrl.critical:
                    case_critical_misses += 1
                continue
            if actual_status == ControlStatus.UNKNOWN.value:
                case_unknown += 1
            if actual_status == exp_ctrl.expected_status:
                case_matched += 1
            else:
                discrepancies.append(
                    f'control {exp_ctrl.name!r}: expected={exp_ctrl.expected_status!r} actual={actual_status!r}'
                )
                if exp_ctrl.critical:
                    case_critical_misses += 1

        for exp_opt in case.expected_options:
            case_total += 1
            actual_status = actual_options.get(exp_opt.name)
            if actual_status is None:
                discrepancies.append(
                    f'option {exp_opt.name!r}: expected={exp_opt.expected_status!r} actual=MISSING'
                )
                continue
            if actual_status == OptionStatus.CONDITIONAL_ON_UNKNOWN.value:
                case_unknown += 1
            if actual_status == exp_opt.expected_status:
                case_matched += 1
            else:
                discrepancies.append(
                    f'option {exp_opt.name!r}: expected={exp_opt.expected_status!r} actual={actual_status!r}'
                )

        if case.expected_delivery_blocked is not None:
            if actual_blocked is None:
                raise BenchmarkError(
                    f'Actual result for case {case.case_id!r} is missing delivery_blocked '
                    'required by expected_delivery_blocked'
                )
            case_total += 1
            if actual_blocked == case.expected_delivery_blocked:
                case_matched += 1
            else:
                discrepancies.append(
                    f'delivery_blocked: expected={case.expected_delivery_blocked} actual={actual_blocked}'
                )

        evaluations.append(
            CaseEvaluation(
                case_id=case.case_id,
                matched_items=case_matched,
                total_items=case_total,
                unknown_items=case_unknown,
                critical_limit_misses=case_critical_misses,
                parcel_mismatch=parcel_mismatch,
                cross_account_leak=cross_account_leak,
                discrepancies=tuple(discrepancies),
            )
        )

        total_items += case_total
        matched_items += case_matched
        unknown_items += case_unknown
        critical_limit_misses += case_critical_misses
        if parcel_mismatch:
            parcel_mismatches += 1
        if cross_account_leak:
            cross_account_leaks += 1

    agreement_rate = matched_items / total_items if total_items else 0.0
    unknown_rate = unknown_items / total_items if total_items else 0.0
    unique_addresses = len(address_keys)
    covered_scenarios = tuple(sorted(covered_map.values()))

    release_blockers: list[str] = []
    if mode == 'backtest':
        release_blockers.append(
            'Historical backtest does not substitute for a PRD §8 independent planner blind test'
        )
    if unique_addresses < min_addresses:
        release_blockers.append(
            f'Unique address count below PRD §8 minimum: {unique_addresses} < {min_addresses}'
        )
    if agreement_rate < min_agreement:
        release_blockers.append(
            f'Agreement rate below threshold: {agreement_rate:.4f} < {min_agreement:.4f}'
        )
    if critical_limit_misses > 0:
        release_blockers.append(f'Critical limit misses detected: {critical_limit_misses}')
    if parcel_mismatches > 0:
        release_blockers.append(f'Parcel mismatches detected: {parcel_mismatches}')
    if cross_account_leaks > 0:
        release_blockers.append(f'Cross-account leaks detected: {cross_account_leaks}')

    missing_scenarios = tuple(
        s for s in norm_required if s.casefold() not in covered_map
    )
    if missing_scenarios:
        release_blockers.append(
            f'Missing required PRD §8 scenarios: {", ".join(missing_scenarios)}'
        )

    prd_s8_eligible = (mode == 'blind_test') and not release_blockers

    return BenchmarkReport(
        mode=mode,
        sample_size=len(cases),
        unique_addresses=unique_addresses,
        total_items=total_items,
        matched_items=matched_items,
        agreement_rate=agreement_rate,
        unknown_items=unknown_items,
        unknown_rate=unknown_rate,
        critical_limit_misses=critical_limit_misses,
        parcel_mismatches=parcel_mismatches,
        cross_account_leaks=cross_account_leaks,
        covered_scenarios=covered_scenarios,
        prd_s8_eligible=prd_s8_eligible,
        release_blockers=tuple(release_blockers),
        cases=tuple(evaluations),
    )

"""PRD §8 blind-test readiness harness, 10-address scenario matrix, and governance gates.

Extends `aiyo_au_nsw_feasibility_report.screening.benchmark` with:
- multi-dwelling scenario coverage verification (at least 2 dwelling types),
- commercial governance checks (non-synthetic, independent planner ID, review
  date, commercial licence reference and release approver), and
- a deterministic 10-address synthetic dry-run matrix that exercises the full
  G1 screening + benchmark pipeline while strictly blocking commercial release
  (`commercial_release_ready = False`).

Pure domain/application core: zero network, filesystem or wall-clock imports
(Ports & Adapters compliant).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from aiyo_au_nsw_feasibility_report.screening.benchmark import (
    DEFAULT_REQUIRED_SCENARIOS,
    BenchmarkCase,
    BenchmarkError,
    BenchmarkReport,
    ExpectedControl,
    ExpectedOption,
    evaluate_benchmark,
)
from aiyo_all_countries_shared.evidence.domain import (
    Control,
    ControlStatus,
    EvidenceStatus,
    Finding,
    OptionStatus,
    assess_control,
)

DWELLING_SCENARIO_TAGS = (
    'single_dwelling',
    'secondary_dwelling',
    'dual_occupancy',
    'townhouse',
    'apartment',
    'shop_top_housing',
)


@dataclass(frozen=True)
class BlindTestGovernance:
    synthetic: bool
    independent_planner_id: str | None = None
    review_date: str | None = None
    commercial_licence_ref: str | None = None
    release_approver: str | None = None

    def as_dict(self) -> dict:
        return {
            'synthetic': self.synthetic,
            'independent_planner_id': self.independent_planner_id,
            'review_date': self.review_date,
            'commercial_licence_ref': self.commercial_licence_ref,
            'release_approver': self.release_approver,
        }


@dataclass(frozen=True)
class BlindTestReadiness:
    benchmark: BenchmarkReport
    governance: BlindTestGovernance
    covered_dwelling_scenarios: tuple[str, ...]
    commercial_release_ready: bool
    governance_blockers: tuple[str, ...]

    def as_dict(self) -> dict:
        return {
            'benchmark': self.benchmark.as_dict(),
            'governance': self.governance.as_dict(),
            'covered_dwelling_scenarios': list(self.covered_dwelling_scenarios),
            'commercial_release_ready': self.commercial_release_ready,
            'governance_blockers': list(self.governance_blockers),
        }


def _non_empty(value: str | None) -> bool:
    return isinstance(value, str) and bool(value.strip())


def evaluate_blind_test_pack(
    cases: Sequence[BenchmarkCase],
    actual_results_by_case_id: Mapping[str, object],
    governance: BlindTestGovernance,
    *,
    min_agreement: float = 0.95,
    min_addresses: int = 10,
    required_scenarios: Sequence[str] = DEFAULT_REQUIRED_SCENARIOS,
    min_dwelling_scenarios: int = 2,
) -> BlindTestReadiness:
    """Evaluate a PRD §8 blind-test pack plus commercial governance signoffs."""
    if not isinstance(governance, BlindTestGovernance):
        raise BenchmarkError('governance must be a BlindTestGovernance instance')
    if isinstance(min_dwelling_scenarios, bool) or not isinstance(min_dwelling_scenarios, int) or min_dwelling_scenarios < 1:
        raise BenchmarkError('min_dwelling_scenarios must be an integer >= 1')

    report = evaluate_benchmark(
        cases,
        actual_results_by_case_id,
        mode='blind_test',
        min_agreement=min_agreement,
        min_addresses=min_addresses,
        required_scenarios=required_scenarios,
    )

    covered_lower = {tag.casefold() for tag in report.covered_scenarios}
    covered_dwellings = tuple(tag for tag in DWELLING_SCENARIO_TAGS if tag in covered_lower)

    blockers: list[str] = list(report.release_blockers)
    if len(covered_dwellings) < min_dwelling_scenarios:
        blockers.append(
            f'Dwelling scenario diversity below PRD §8 minimum: {len(covered_dwellings)} < {min_dwelling_scenarios}'
        )
    if governance.synthetic:
        blockers.append('Synthetic dry run cannot satisfy PRD §8 commercial blind test')
    if not _non_empty(governance.independent_planner_id):
        blockers.append('Missing independent planner review identifier')
    if not _non_empty(governance.review_date):
        blockers.append('Missing independent planner review date')
    if not _non_empty(governance.commercial_licence_ref):
        blockers.append('Missing commercial data licence confirmation')
    if not _non_empty(governance.release_approver):
        blockers.append('Missing formal release approval signoff')

    commercial_ready = report.prd_s8_eligible and not blockers
    return BlindTestReadiness(
        benchmark=report,
        governance=governance,
        covered_dwelling_scenarios=covered_dwellings,
        commercial_release_ready=commercial_ready,
        governance_blockers=tuple(blockers),
    )


def synthetic_matrix_10() -> tuple[tuple[BenchmarkCase, ...], dict[str, dict]]:
    """Build a 10-unique-address synthetic NSW scenario matrix for dry-run verification.

    Covers strata, flood, heritage, 6 dwelling scenarios, conflict handling and
    unknown-risk blocking. Strictly synthetic (`synthetic=True`).
    """
    specs = (
        ('BT-01', '101 Sample St, Penrith NSW 2750', ('1//DP910001',), ('single_dwelling', 'clean'),
         {'zoning': 'consistent', 'height': 'consistent', 'flood': 'consistent', 'heritage': 'consistent'},
         'worth_investigating', False),
        ('BT-02', '102 Sample St, Penrith NSW 2750', ('2//DP910002',), ('secondary_dwelling', 'flood'),
         {'zoning': 'consistent', 'height': 'consistent', 'flood': 'consistent', 'heritage': 'consistent'},
         'worth_investigating', False),
        ('BT-03', '103 Sample St, Penrith NSW 2750', ('3//DP910003',), ('dual_occupancy', 'heritage'),
         {'zoning': 'consistent', 'height': 'consistent', 'flood': 'consistent', 'heritage': 'consistent'},
         'worth_investigating', False),
        ('BT-04', '104 Sample St, Penrith NSW 2750', ('4//DP910004',), ('townhouse', 'strata'),
         {'zoning': 'consistent', 'height': 'consistent', 'flood': 'consistent', 'strata': 'consistent'},
         'worth_investigating', False),
        ('BT-05', '105 Sample St, Penrith NSW 2750', ('5//DP910005',), ('apartment', 'strata', 'flood'),
         {'zoning': 'consistent', 'height': 'consistent', 'flood': 'consistent', 'strata': 'consistent'},
         'worth_investigating', False),
        ('BT-06', '106 Sample St, Penrith NSW 2750', ('6//DP910006',), ('shop_top_housing', 'heritage'),
         {'zoning': 'consistent', 'height': 'consistent', 'fsr': 'consistent', 'heritage': 'consistent'},
         'worth_investigating', False),
        ('BT-07', '107 Sample St, Penrith NSW 2750', ('7//DP910007',), ('apartment', 'unknown_risk'),
         {'zoning': 'consistent', 'flood': 'unknown', 'heritage': 'consistent'},
         'conditional_on_unknown', True),
        ('BT-08', '108 Sample St, Penrith NSW 2750', ('8//DP910008',), ('townhouse', 'conflict_control'),
         {'zoning': 'consistent', 'height': 'conflict', 'flood': 'consistent'},
         'conditional_on_conflict', False),
        ('BT-09', '109 Sample St, Penrith NSW 2750', ('9//DP910009',), ('single_dwelling', 'flood', 'excluded'),
         {'zoning': 'consistent', 'flood': 'consistent', 'heritage': 'consistent'},
         'likely_excluded', False),
        ('BT-10', '110 Sample St, Penrith NSW 2750', ('10//DP910010',), ('dual_occupancy', 'strata', 'heritage'),
         {'zoning': 'consistent', 'height': 'consistent', 'strata': 'consistent', 'heritage': 'consistent'},
         'worth_investigating', False),
    )

    cases: list[BenchmarkCase] = []
    actuals: dict[str, dict] = {}
    for cid, address, parcels, tags, ctrl_map, option_status, blocked in specs:
        exp_controls = tuple(
            ExpectedControl(name=name, expected_status=status, critical=(name in ('flood', 'heritage', 'strata')))
            for name, status in ctrl_map.items()
        )
        # Exercise the real `assess_control` domain logic for each control.
        assessed_controls = []
        for name, target_status in ctrl_map.items():
            if target_status == ControlStatus.CONSISTENT.value:
                findings = (Finding('SYN-SRC', EvidenceStatus.CONFIRMED, f'{name}-ok'),)
            elif target_status == ControlStatus.CONFLICT.value:
                findings = (
                    Finding('SYN-SRC-A', EvidenceStatus.CONFIRMED, '20 m'),
                    Finding('SYN-SRC-B', EvidenceStatus.CONFIRMED, '24 m'),
                )
            else:
                findings = (Finding('SYN-SRC', EvidenceStatus.UNKNOWN, ''),)
            assessed = assess_control(Control(name=name, critical=(name in ('flood', 'heritage', 'strata')), findings=findings))
            assessed_controls.append({'name': assessed.name, 'status': assessed.status.value})

        cases.append(
            BenchmarkCase(
                case_id=cid,
                parcel_ids=parcels,
                scenario_tags=tags,
                expected_controls=exp_controls,
                expected_options=(ExpectedOption(name='primary_option', expected_status=option_status),),
                expected_delivery_blocked=blocked,
                address=address,
                account_id='acct-synthetic-dry-run',
            )
        )
        actuals[cid] = {
            'parcel_ids': list(parcels),
            'controls': assessed_controls,
            'options': [{'name': 'primary_option', 'status': OptionStatus(option_status).value}],
            'delivery_blocked': blocked,
            'account_id': 'acct-synthetic-dry-run',
        }
    return tuple(cases), actuals

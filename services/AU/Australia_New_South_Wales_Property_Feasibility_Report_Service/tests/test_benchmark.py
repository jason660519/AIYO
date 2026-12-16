import json
from pathlib import Path
import sys
import unittest

SRC = Path(__file__).resolve().parents[1] / 'src' / 'aiyo_au_nsw_feasibility_report'

from aiyo_au_nsw_feasibility_report.screening.benchmark import (
    BenchmarkCase,
    BenchmarkError,
    ExpectedControl,
    ExpectedOption,
    evaluate_benchmark,
)
from aiyo_all_countries_shared.evidence.domain import ControlStatus, OptionStatus
from aiyo_all_countries_shared.evidence.engine import screen
from aiyo_au_nsw_feasibility_report.screening.synthetic import AS_OF, SyntheticEvidence


def _make_passing_suite(count: int = 10):
    """Build a 100% synthetic suite of benchmark cases and matching actual results."""
    tag_cycle = (('strata', 'apartment'), ('flood', 'apartment'), ('heritage', 'mixed_use'))
    cases = []
    actuals = {}
    for idx in range(1, count + 1):
        case_id = f'SYN-{idx:02d}'
        parcel = f'{idx}//DP9000{idx:02d}'
        tags = tag_cycle[(idx - 1) % len(tag_cycle)]
        cases.append(
            BenchmarkCase(
                case_id=case_id,
                parcel_ids=(parcel,),
                scenario_tags=tags,
                expected_controls=(
                    ExpectedControl('zoning', ControlStatus.CONSISTENT.value, critical=True),
                    ExpectedControl('flood', ControlStatus.CONSISTENT.value, critical=True),
                    ExpectedControl('parking', ControlStatus.CONSISTENT.value, critical=False),
                ),
                expected_options=(
                    ExpectedOption('Residential flat building', OptionStatus.WORTH_INVESTIGATING.value),
                ),
                expected_delivery_blocked=False,
                address=f'{idx} Sample Street, Fixturetown NSW 2000',
            )
        )
        actuals[case_id] = {
            'parcel_ids': [parcel],
            'delivery_blocked': False,
            'controls': [
                {'name': 'zoning', 'status': 'consistent', 'critical': True},
                {'name': 'flood', 'status': 'consistent', 'critical': True},
                {'name': 'parking', 'status': 'consistent', 'critical': False},
            ],
            'options': [
                {'name': 'Residential flat building', 'status': 'worth_investigating'},
            ],
        }
    return tuple(cases), actuals


class BenchmarkEvaluatorTests(unittest.TestCase):
    def test_blind_test_passes_prd_s8_and_serializes_deterministically(self):
        cases, actuals = _make_passing_suite(10)
        report = evaluate_benchmark(cases, actuals, mode='blind_test')
        self.assertEqual(report.mode, 'blind_test')
        self.assertEqual(report.sample_size, 10)
        self.assertEqual(report.unique_addresses, 10)
        self.assertEqual(report.total_items, 50)
        self.assertEqual(report.matched_items, 50)
        self.assertEqual(report.agreement_rate, 1.0)
        self.assertEqual(report.unknown_items, 0)
        self.assertEqual(report.unknown_rate, 0.0)
        self.assertEqual(report.critical_limit_misses, 0)
        self.assertEqual(report.parcel_mismatches, 0)
        self.assertEqual(report.cross_account_leaks, 0)
        self.assertTrue({'strata', 'flood', 'heritage'}.issubset(set(report.covered_scenarios)))
        self.assertTrue(report.prd_s8_eligible)
        self.assertEqual(report.release_blockers, ())

        payload = report.as_dict()
        dumped_a = json.dumps(payload, sort_keys=True)
        dumped_b = json.dumps(report.as_dict(), sort_keys=True)
        self.assertEqual(dumped_a, dumped_b)
        self.assertEqual(payload['prd_s8_eligible'], True)
        self.assertEqual(len(payload['cases']), 10)

    def test_backtest_mode_always_blocks_prd_s8_even_at_perfect_score(self):
        cases, actuals = _make_passing_suite(12)
        report = evaluate_benchmark(cases, actuals, mode='backtest')
        self.assertEqual(report.agreement_rate, 1.0)
        self.assertEqual(report.unique_addresses, 12)
        self.assertFalse(report.prd_s8_eligible)
        self.assertEqual(len(report.release_blockers), 1)
        self.assertIn('blind test', report.release_blockers[0].lower())

    def test_agreement_below_threshold_blocks_release(self):
        cases, actuals = _make_passing_suite(10)
        # Flip non-critical parking control on 3 cases -> 47/50 = 0.94 < 0.95
        for idx in (1, 2, 3):
            actuals[f'SYN-{idx:02d}']['controls'][2]['status'] = 'unknown'
        report = evaluate_benchmark(cases, actuals, mode='blind_test')
        self.assertEqual(report.critical_limit_misses, 0)
        self.assertAlmostEqual(report.agreement_rate, 47 / 50)
        self.assertEqual(report.unknown_items, 3)
        self.assertAlmostEqual(report.unknown_rate, 3 / 50)
        self.assertFalse(report.prd_s8_eligible)
        self.assertTrue(any('Agreement rate' in b for b in report.release_blockers))

    def test_critical_limit_miss_blocks_release_for_dropped_or_falsely_cleared_controls(self):
        cases, actuals = _make_passing_suite(10)
        # Case 1: reference expects critical flood = 'conflict', actual falsely reports 'consistent'
        case1 = cases[0]
        cases = (
            BenchmarkCase(
                case_id=case1.case_id,
                parcel_ids=case1.parcel_ids,
                scenario_tags=case1.scenario_tags,
                expected_controls=(
                    ExpectedControl('zoning', 'consistent', critical=True),
                    ExpectedControl('flood', 'conflict', critical=True),
                    ExpectedControl('parking', 'consistent', critical=False),
                ),
                expected_options=case1.expected_options,
                expected_delivery_blocked=False,
                address=case1.address,
            ),
            *cases[1:],
        )
        # Case 2: actual drops critical 'zoning' control entirely
        actuals['SYN-02']['controls'] = [
            c for c in actuals['SYN-02']['controls'] if c['name'] != 'zoning'
        ]
        # Case 3: vice versa — reference expects critical 'flood' = 'consistent', actual reports 'unknown'
        actuals['SYN-03']['controls'][1]['status'] = 'unknown'

        report = evaluate_benchmark(cases, actuals, mode='blind_test', min_agreement=0.50)
        self.assertEqual(report.critical_limit_misses, 3)
        self.assertFalse(report.prd_s8_eligible)
        self.assertTrue(any('Critical limit misses' in b for b in report.release_blockers))
        self.assertEqual(report.cases[0].critical_limit_misses, 1)
        self.assertEqual(report.cases[1].critical_limit_misses, 1)
        self.assertEqual(report.cases[2].critical_limit_misses, 1)

    def test_parcel_mismatch_blocks_release_and_supports_parcels_key(self):
        cases, actuals = _make_passing_suite(10)
        # Convert SYN-01 to use 'parcels' key (matching), SYN-02 to mismatched 'parcels'
        actuals['SYN-01']['parcels'] = actuals['SYN-01'].pop('parcel_ids')
        actuals['SYN-02'].pop('parcel_ids')
        actuals['SYN-02']['parcels'] = ['999//DP999999']

        report = evaluate_benchmark(cases, actuals, mode='blind_test')
        self.assertEqual(report.parcel_mismatches, 1)
        self.assertFalse(report.cases[0].parcel_mismatch)
        self.assertTrue(report.cases[1].parcel_mismatch)
        self.assertFalse(report.prd_s8_eligible)
        self.assertTrue(any('Parcel mismatches' in b for b in report.release_blockers))

    def test_cross_account_leak_blocks_release_via_flag_or_account_mismatch(self):
        cases, actuals = _make_passing_suite(10)
        actuals['SYN-01']['cross_account_leak'] = True
        case2 = cases[1]
        cases = (
            cases[0],
            BenchmarkCase(
                case_id=case2.case_id,
                parcel_ids=case2.parcel_ids,
                scenario_tags=case2.scenario_tags,
                expected_controls=case2.expected_controls,
                expected_options=case2.expected_options,
                expected_delivery_blocked=case2.expected_delivery_blocked,
                address=case2.address,
                account_id='acct-alpha',
            ),
            *cases[2:],
        )
        actuals['SYN-02']['account_id'] = 'acct-beta'

        report = evaluate_benchmark(cases, actuals, mode='blind_test')
        self.assertEqual(report.cross_account_leaks, 2)
        self.assertTrue(report.cases[0].cross_account_leak)
        self.assertTrue(report.cases[1].cross_account_leak)
        self.assertFalse(report.prd_s8_eligible)
        self.assertTrue(any('Cross-account leaks' in b for b in report.release_blockers))

    def test_missing_required_scenarios_and_duplicate_addresses_block_release(self):
        cases, actuals = _make_passing_suite(10)
        # Drop 'heritage' tag and reuse address of case 1 on case 10 -> 9 unique addresses
        rebuilt = []
        for idx, case in enumerate(cases):
            tags = tuple(t for t in case.scenario_tags if t != 'heritage') or ('strata',)
            addr = cases[0].address if idx == 9 else case.address
            rebuilt.append(
                BenchmarkCase(
                    case_id=case.case_id,
                    parcel_ids=case.parcel_ids,
                    scenario_tags=tags,
                    expected_controls=case.expected_controls,
                    expected_options=case.expected_options,
                    expected_delivery_blocked=case.expected_delivery_blocked,
                    address=addr,
                )
            )
        report = evaluate_benchmark(tuple(rebuilt), actuals, mode='blind_test')
        self.assertEqual(report.sample_size, 10)
        self.assertEqual(report.unique_addresses, 9)
        self.assertFalse(report.prd_s8_eligible)
        self.assertTrue(any('Unique address count' in b for b in report.release_blockers))
        self.assertTrue(any('heritage' in b for b in report.release_blockers))

    def test_accepts_screening_result_directly_and_tracks_unknowns(self):
        provider = SyntheticEvidence()
        screening_result = screen(provider, 'TEST-A', ('X/1',), 'Housing', AS_OF)
        case = BenchmarkCase(
            case_id='SYN-ENGINE-A',
            parcel_ids=('X/1',),
            scenario_tags=('flood', 'strata', 'heritage'),
            expected_controls=(
                ExpectedControl('fsr', 'conflict', critical=False),
                ExpectedControl('flood', 'unknown', critical=True),
            ),
            expected_options=(
                ExpectedOption('Secondary dwelling (granny flat)', 'conditional_on_unknown'),
                ExpectedOption('Dual occupancy', 'conditional_on_conflict'),
            ),
            expected_delivery_blocked=True,
        )
        report = evaluate_benchmark(
            (case,),
            {'SYN-ENGINE-A': screening_result},
            mode='blind_test',
            min_addresses=1,
        )
        self.assertTrue(report.prd_s8_eligible)
        self.assertEqual(report.agreement_rate, 1.0)
        self.assertEqual(report.unknown_items, 2)  # flood control + granny flat option
        self.assertAlmostEqual(report.unknown_rate, 2 / 5)

    def test_invalid_inputs_raise_benchmark_error(self):
        cases, actuals = _make_passing_suite(1)

        with self.assertRaises(BenchmarkError):
            evaluate_benchmark(cases, actuals, mode='production')
        with self.assertRaises(BenchmarkError):
            evaluate_benchmark((), actuals)
        with self.assertRaises(BenchmarkError):
            evaluate_benchmark(cases, {})
        with self.assertRaises(BenchmarkError):
            evaluate_benchmark((cases[0], cases[0]), actuals)
        with self.assertRaises(BenchmarkError):
            evaluate_benchmark(cases, actuals, min_agreement=1.5)
        with self.assertRaises(BenchmarkError):
            evaluate_benchmark(cases, actuals, min_addresses=0)
        with self.assertRaises(BenchmarkError):
            evaluate_benchmark(
                (
                    BenchmarkCase(
                        case_id='BAD-STATUS',
                        parcel_ids=('1//DP1',),
                        scenario_tags=('flood',),
                        expected_controls=(ExpectedControl('flood', 'invalid_status'),),
                        expected_options=(),
                    ),
                ),
                {'BAD-STATUS': actuals['SYN-01']},
            )
        with self.assertRaises(BenchmarkError):
            evaluate_benchmark(
                (
                    BenchmarkCase(
                        case_id='EMPTY-EXPECTATIONS',
                        parcel_ids=('1//DP1',),
                        scenario_tags=('flood',),
                        expected_controls=(),
                        expected_options=(),
                    ),
                ),
                {'EMPTY-EXPECTATIONS': actuals['SYN-01']},
            )
        bad_actual = dict(actuals['SYN-01'])
        bad_actual['parcels'] = ['99//DP99']  # conflicts with parcel_ids
        with self.assertRaises(BenchmarkError):
            evaluate_benchmark(cases, {'SYN-01': bad_actual})
        no_parcels = {k: v for k, v in actuals['SYN-01'].items() if k != 'parcel_ids'}
        with self.assertRaises(BenchmarkError):
            evaluate_benchmark(cases, {'SYN-01': no_parcels})


if __name__ == '__main__':
    unittest.main()

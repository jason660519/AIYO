"""Unit tests for the PRD §8 blind-test readiness harness and 10-address matrix."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

from aiyo_au_nsw_feasibility_report.screening.blind_test import (
    BlindTestGovernance,
    evaluate_blind_test_pack,
    synthetic_matrix_10,
)


class BlindTestReadinessTests(unittest.TestCase):
    def test_synthetic_10_address_matrix_passes_technical_metrics_but_blocks_commercial_release(self):
        cases, actuals = synthetic_matrix_10()
        readiness = evaluate_blind_test_pack(
            cases,
            actuals,
            BlindTestGovernance(synthetic=True),
        )
        self.assertEqual(readiness.benchmark.sample_size, 10)
        self.assertEqual(readiness.benchmark.unique_addresses, 10)
        self.assertEqual(readiness.benchmark.agreement_rate, 1.0)
        self.assertEqual(readiness.benchmark.critical_limit_misses, 0)
        self.assertEqual(readiness.benchmark.parcel_mismatches, 0)
        self.assertEqual(readiness.benchmark.cross_account_leaks, 0)
        self.assertGreaterEqual(len(readiness.covered_dwelling_scenarios), 5)
        self.assertTrue(readiness.benchmark.prd_s8_eligible)
        self.assertFalse(readiness.commercial_release_ready)
        self.assertTrue(
            any('Synthetic dry run' in b for b in readiness.governance_blockers)
        )

    def test_non_synthetic_with_full_governance_signoff_unlocks_commercial_ready(self):
        cases, actuals = synthetic_matrix_10()
        gov = BlindTestGovernance(
            synthetic=False,
            independent_planner_id='PIA-PLANNER-001',
            review_date='2026-12-20',
            commercial_licence_ref='NSW-DATA-LIC-2026-01',
            release_approver='owner-jason',
        )
        readiness = evaluate_blind_test_pack(cases, actuals, gov)
        self.assertTrue(readiness.commercial_release_ready)
        self.assertEqual(readiness.governance_blockers, ())

    def test_missing_governance_fields_or_dwelling_diversity_blocks_release(self):
        cases, actuals = synthetic_matrix_10()
        gov = BlindTestGovernance(
            synthetic=False,
            independent_planner_id='PIA-PLANNER-001',
            review_date='2026-12-20',
            commercial_licence_ref='',
            release_approver='owner-jason',
        )
        missing_lic = evaluate_blind_test_pack(cases, actuals, gov)
        self.assertFalse(missing_lic.commercial_release_ready)
        self.assertTrue(any('commercial data licence' in b for b in missing_lic.governance_blockers))

        narrow_cases = tuple(
            replace(c, scenario_tags=tuple(t for t in c.scenario_tags if t not in (
                'secondary_dwelling', 'dual_occupancy', 'townhouse', 'apartment', 'shop_top_housing'
            )) + ('single_dwelling',))
            for c in cases
        )
        narrow = evaluate_blind_test_pack(
            narrow_cases,
            actuals,
            replace(gov, commercial_licence_ref='LIC-OK'),
        )
        self.assertFalse(narrow.commercial_release_ready)
        self.assertTrue(any('Dwelling scenario diversity' in b for b in narrow.governance_blockers))


if __name__ == '__main__':
    unittest.main()

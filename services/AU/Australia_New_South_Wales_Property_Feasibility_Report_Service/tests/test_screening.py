import json
from pathlib import Path
import subprocess
import sys
import unittest

from jsonschema import Draft202012Validator

SRC = Path(__file__).resolve().parents[1] / 'src' / 'aiyo_au_nsw_feasibility_report'

from aiyo_au_nsw_feasibility_report.screening.__main__ import validator
from aiyo_all_countries_shared.evidence.domain import CapacityClass, ControlStatus, OptionStatus
from aiyo_all_countries_shared.evidence.engine import approve_capacity, massing_preview_claim, screen, summarise
from aiyo_au_nsw_feasibility_report.screening.synthetic import AS_OF, ScreeningResolver, SyntheticEvidence


class ScreeningTests(unittest.TestCase):
    def setUp(self):
        self.provider = SyntheticEvidence()
        self.resolver = ScreeningResolver()

    def result(self, code, purpose='Housing', parcels=('X/1',)):
        return screen(self.provider, code, parcels, purpose, AS_OF)

    def option(self, result, name):
        return next(o for o in result.options if o.name == name)

    def test_conflict_holds_affected_options_without_picking_a_value(self):
        result = self.result('TEST-A')
        fsr = next(c for c in result.controls if c.name == 'fsr')
        self.assertEqual(fsr.status, ControlStatus.CONFLICT)
        self.assertIn('0.5', fsr.detail)
        self.assertIn('1.0', fsr.detail)
        dual = self.option(result, 'Dual occupancy')
        self.assertEqual(dual.status, OptionStatus.CONDITIONAL_ON_CONFLICT)
        self.assertEqual(dual.holding, ('fsr',))
        self.assertEqual(dual.missing, ('flood',))  # conflict wins, unknown still listed
        self.assertEqual(summarise(result.options)['conditional_on_conflict'], 2)

    def test_missing_risk_layer_is_unknown_and_blocks_delivery(self):
        result = self.result('TEST-A')
        flood = next(c for c in result.controls if c.name == 'flood')
        self.assertEqual(flood.status, ControlStatus.UNKNOWN)
        self.assertTrue(flood.critical)
        self.assertTrue(result.delivery_blocked)
        self.assertTrue(any('flood' in reason for reason in result.block_reasons))
        dwelling = self.option(result, 'Secondary dwelling (granny flat)')
        self.assertEqual(dwelling.status, OptionStatus.CONDITIONAL_ON_UNKNOWN)
        self.assertEqual(dwelling.missing, ('flood',))
        self.assertNotIn('no risk', dwelling.basis.lower())

    def test_zero_option_report_is_deliverable_with_evidence(self):
        result = self.result('TEST-C', parcels=('6/DP100',))
        self.assertFalse(result.delivery_blocked)
        self.assertTrue(all(o.status is OptionStatus.LIKELY_EXCLUDED for o in result.options))
        self.assertEqual(summarise(result.options)['likely_excluded'], 3)
        for option in result.options:
            self.assertTrue(option.basis)
            self.assertTrue(option.evidence)
            self.assertTrue(option.holding == () and option.missing == ())

    def test_clean_jurisdiction_worth_investigating_and_one_exclusion(self):
        result = self.result('TEST-D', parcels=('5/DP100',))
        self.assertFalse(result.delivery_blocked)
        self.assertEqual(self.option(result, 'Secondary dwelling (granny flat)').status,
                         OptionStatus.WORTH_INVESTIGATING)
        self.assertEqual(self.option(result, 'Dual occupancy').status,
                         OptionStatus.WORTH_INVESTIGATING)
        excluded = self.option(result, 'Multi-dwelling housing')
        self.assertEqual(excluded.status, OptionStatus.LIKELY_EXCLUDED)
        self.assertTrue(excluded.basis)

    def test_capacity_claim_is_concept_only(self):
        claim = massing_preview_claim('G+9 massing preview', 16, 'Synthetic G+9 fixture')
        self.assertEqual(claim.classification, CapacityClass.CONCEPT)
        self.assertNotEqual(claim.classification, CapacityClass.APPROVED)
        with self.assertRaises(ValueError):
            approve_capacity()

    def test_revision_is_stable_and_input_sensitive(self):
        first = self.result('TEST-A', purpose='Housing')
        self.assertEqual(first.revision, self.result('TEST-A', purpose='Housing').revision)
        self.assertNotEqual(first.revision, self.result('TEST-A', purpose='Retail').revision)
        self.assertNotEqual(first.revision, self.result('TEST-A', parcels=('Y/1',)).revision)

    def test_confirmed_absence_is_consistent_not_unknown(self):
        result = self.result('TEST-D')
        flood = next(c for c in result.controls if c.name == 'flood')
        self.assertEqual(flood.status, ControlStatus.CONSISTENT)
        self.assertIn('not mapped', flood.detail)

    def test_contracts(self):
        for name in ('request', 'result'):
            Draft202012Validator.check_schema(validator(name).schema)
        for bad in ({'version': 'g1.v2', 'query': 'a', 'purpose': 'b'},
                    {'version': 'g1.v1', 'query': ' ', 'purpose': 'b'},
                    {'version': 'g1.v1', 'query': 'a', 'purpose': ' '},
                    {'version': 'g1.v1', 'query': 'a'},
                    {'version': 'g1.v1', 'query': 'a', 'purpose': 'b', 'extra': 1}):
            self.assertFalse(validator('request').is_valid(bad))

    def cli(self, data):
        return subprocess.run([sys.executable, '-B', '-m', 'aiyo_au_nsw_feasibility_report.screening'], cwd=SRC,
                              input=data, text=True, capture_output=True)

    def test_cli_round_trip_and_schema(self):
        run = self.cli(json.dumps({'version': 'g1.v1', 'query': '1 Demo Lane',
                                   'purpose': 'Housing'}))
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result['status'], 'screened')
        self.assertTrue(result['synthetic'])
        self.assertTrue(validator('result').is_valid(result))
        self.assertTrue(result['delivery_blocked'])
        result['delivery_blocked'] = not result['delivery_blocked']
        result['status'] = 'address_required'
        self.assertFalse(validator('result').is_valid(result))

    def test_cli_unsupported_and_unknown_and_bad_input(self):
        unsupported = json.loads(self.cli(json.dumps(
            {'version': 'g1.v1', 'query': '4 Demo Lane', 'purpose': 'Housing'})).stdout)
        self.assertEqual(unsupported['status'], 'unsupported_jurisdiction')
        self.assertTrue(unsupported['delivery_blocked'])
        self.assertIsNone(unsupported['revision'])
        unknown = json.loads(self.cli(json.dumps(
            {'version': 'g1.v1', 'query': 'Unmapped', 'purpose': 'Housing'})).stdout)
        self.assertEqual(unknown['status'], 'address_required')
        for data in ('{', '{}', '{"version":"g1.v1","query":"a","query":"b","purpose":"c"}'):
            run = self.cli(data)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(run.stdout, '')

    def test_resolver_covers_g0_and_g1_addresses(self):
        self.assertIsNotNone(self.resolver.resolve('2 Demo Lane'))
        self.assertIsNotNone(self.resolver.resolve('5 Clean Lane'))
        self.assertIsNone(self.resolver.resolve('Nothing Here'))

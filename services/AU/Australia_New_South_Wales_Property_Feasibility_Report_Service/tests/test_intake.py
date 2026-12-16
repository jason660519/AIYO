from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import Mock

from jsonschema import Draft202012Validator

SRC = Path(__file__).resolve().parents[1] / 'src' / 'aiyo_au_nsw_feasibility_report'

from aiyo_all_countries_shared.intake.domain import assess
from aiyo_au_nsw_feasibility_report.intake.synthetic import SyntheticResolver
from aiyo_au_nsw_feasibility_report.intake.__main__ import validator


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.inputs = dict(resolver=SyntheticResolver(), query='2 Demo Lane',
                           purpose='Housing', included=['2/DP100', '3/DP100'],
                           excluded=[], confirm=None)

    def check_scope(self, expected, **changes):
        decision = assess(**(self.inputs | changes))
        self.assertEqual(decision.status, expected)
        self.assertEqual(decision.payment_eligible, expected == 'confirmed')
        return decision.scope

    def test_single_and_lot_lookup_require_explicit_confirmation(self):
        single = dict(query=' 1 DEMO   Lane ', included=['1/DP100'])
        draft = self.check_scope('confirmation_required', **single)
        self.assertEqual(draft.address.canonical, '1 Demo Lane')
        self.check_scope('confirmed', **single, confirm=draft.revision)
        self.check_scope('confirmation_required', query='2/dp100', included=['2/DP100'])

    def test_all_candidates_must_be_accounted_for(self):
        for included, excluded in [([], []), (['2/DP100'], []), ([], self.inputs['included'])]:
            draft = self.check_scope('selection_required', included=included, excluded=excluded)
            self.check_scope('selection_required', included=included, excluded=excluded,
                             confirm=draft.revision)

    def test_ambiguous_address_confirmed_as_group_in_any_order(self):
        draft = self.check_scope('confirmation_required')
        accepted = self.check_scope('confirmed', included=['3/DP100', '2/DP100'],
                                    confirm=draft.revision)
        self.assertEqual(accepted.included, ('2/DP100', '3/DP100'))
        self.assertEqual(accepted, draft)

    def test_exclusion_and_purpose_invalidate_confirmation(self):
        original = self.check_scope('confirmation_required')
        subset = dict(included=['2/DP100'], excluded=['3/DP100'])
        changed = self.check_scope('stale_confirmation', **subset, confirm=original.revision)
        self.check_scope('confirmed', **subset, confirm=changed.revision)
        self.check_scope('stale_confirmation', **subset, confirm=changed.revision,
                         purpose='Retail')
        self.check_scope('purpose_required', purpose='  ', confirm=original.revision)

    def test_invalid_selection(self):
        for ids in [['9/DP100'], ['2/DP100', '2/DP100'], ['3/DP100']]:
            self.check_scope('invalid_selection', included=ids, excluded=['3/DP100'])

    def test_unknown_address(self):
        self.assertIsNone(self.check_scope('address_required', query='Unmapped'))

    def test_unsupported_even_if_confirmed(self):
        other = dict(query='4 Demo Lane', included=['4/DP100'])
        draft = self.check_scope('unsupported_jurisdiction', **other)
        self.assertTrue(draft.address.parcels[0].jurisdiction.reason)
        self.check_scope('unsupported_jurisdiction', **other, confirm=draft.revision)

    def test_resolver_revision_and_coverage(self):
        original = self.check_scope('confirmation_required')
        resolver = Mock()
        address = original.address
        resolver.resolve.return_value = replace(address, source='synthetic-v2')
        self.check_scope('stale_confirmation', resolver=resolver, confirm=original.revision)
        first, second = address.parcels
        resolver.resolve.return_value = replace(address, parcels=(first, first))
        self.check_scope('invalid_candidates', resolver=resolver)
        outside = replace(second, jurisdiction=SyntheticResolver.unsupported)
        resolver.resolve.return_value = replace(address, parcels=(first, outside))
        self.check_scope('unsupported_jurisdiction', resolver=resolver, confirm=original.revision)

    def test_contracts(self):
        for name in ('request', 'result'):
            Draft202012Validator.check_schema(validator(name).schema)
        request = {'version': 'g0.v1', 'query': '1 Demo Lane'}
        for change in ({'version': 'g0.v2'}, {'supported': True}, {'query': ' '},
                       {'included': ['a', 'a']}, {'confirm': True}, {'payment_eligible': True}):
            self.assertFalse(validator('request').is_valid(request | change))

    def cli(self, data):
        return subprocess.run([sys.executable, '-B', '-m', 'aiyo_au_nsw_feasibility_report.intake'], cwd=SRC,
                              input=data, text=True, capture_output=True)

    def test_cli_round_trip(self):
        request = {'version': 'g0.v1', 'query': '2 Demo Lane', 'purpose': '住宅',
                   'included': ['3/DP100'], 'excluded': ['2/DP100']}
        for status in ('confirmation_required', 'confirmed'):
            run = self.cli(json.dumps(request))
            self.assertEqual(run.returncode, 0, run.stderr)
            result = json.loads(run.stdout)
            self.assertEqual(result['status'], status)
            self.assertTrue(result['synthetic'])
            self.assertEqual(result['scope']['purpose'], '住宅')
            self.assertEqual(result['payment_eligible'], status == 'confirmed')
            request['confirm'] = result['revision']
            result['payment_eligible'] = not result['payment_eligible']
            self.assertFalse(validator('result').is_valid(result))

    def test_cli_rejects_malformed_or_ambiguous_request(self):
        for data in ('{', '{"version":"g0.v1","query":"a","query":"b"}', '{}'):
            run = self.cli(data)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(run.stdout, '')

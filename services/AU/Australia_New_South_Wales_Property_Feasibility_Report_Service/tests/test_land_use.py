"""Land Use Table rules and their effect on a synthetic Penrith screen."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aiyo_au_nsw_feasibility_report.workflows.batch_screen import _compare_uses
from aiyo_au_nsw_shared.councils.penrith_city_council_shared.land_use_table import INSTRUMENT, PenrithLandUseTables
from aiyo_au_nsw_shared.functions.public_data import PublicData
from aiyo_au_nsw_feasibility_report.workflows.screen import screen_address
from aiyo_au_nsw_feasibility_report.screening.__main__ import validator
from aiyo_au_nsw_shared.functions.land_use import LandUse, RESIDENTIAL_USES, land_use
import test_nsw_screen

AS_OF = '2026-12-15'


def permitted(zone):
    table = PenrithLandUseTables().zone_table(INSTRUMENT, zone, AS_OF)
    return [use for use in RESIDENTIAL_USES if land_use(table, use) is LandUse.PERMITTED]


class LandUseTableTests(unittest.TestCase):
    def test_zone_verdicts_follow_named_and_group_terms(self):
        self.assertEqual(permitted('R1'), list(RESIDENTIAL_USES))
        self.assertEqual(permitted('R2'), ['dwelling house', 'secondary dwelling',
                                           'dual occupancy', 'shop top housing'])
        self.assertNotIn('residential flat building', permitted('R3'))
        self.assertEqual(permitted('E1'), ['shop top housing'])
        self.assertEqual(permitted('E2'), [])

    def test_unknown_instrument_zone_or_date_has_no_table(self):
        tables = PenrithLandUseTables()
        self.assertIsNone(tables.zone_table('Other LEP 2012', 'R2', AS_OF))
        self.assertIsNone(tables.zone_table(INSTRUMENT, 'RU1', AS_OF))
        self.assertIsNone(tables.zone_table(INSTRUMENT, 'R2', '2026-11-16'))
        self.assertIsNone(tables.zone_table(INSTRUMENT, 'R2', '2027-03-15'))

    def test_reviewer_uses_are_compared_as_sets(self):
        actual = {'controls': [{'name': 'permissibility',
                                'value': 'Zone E1; permitted: shop top housing'}]}
        self.assertEqual(_compare_uses('Shop top housing', actual), 'consistent')
        self.assertEqual(_compare_uses('none', actual), 'conflict')
        self.assertEqual(_compare_uses('none', {'controls': []}), 'unknown')


class PenrithScreenTests(test_nsw_screen.NswScreenTestBase):
    def screen(self, *zones):
        features = [{
            'attributes': {'LABEL': label, 'EPI_NAME': INSTRUMENT, 'LGA_NAME': 'PENRITH'},
            'geometry': {'rings': self.full_cover},
        } for label in zones]
        client = PublicData(self.cache, self._make_transport(zone=features, flood_nearby=[INSTRUMENT]))
        return screen_address(client, '10 Example Street', as_of=AS_OF, out_dir=self.out)

    def test_each_use_gets_an_option_and_prohibited_uses_are_not_excluded(self):
        result = self.screen('E2')
        self.assertTrue(validator('result').is_valid(result['screening']))
        self.assertEqual(len(result['options']), len(RESIDENTIAL_USES))
        self.assertEqual({o['status'] for o in result['options']}, {'conditional_on_unknown'})
        self.assertFalse(result['delivery_blocked'])
        pdf = next(self.out.glob('*.pdf')).read_bytes()
        self.assertIn(b'Conditional: no option is cleared yet', pdf)

    def test_permitted_uses_cite_the_land_use_table(self):
        result = self.screen('E1')
        first = result['options'][0]
        self.assertTrue(first['name'].startswith('Shop top housing (LEP permitted'))
        self.assertEqual(first['status'], 'worth_investigating')
        self.assertIn('NSW-LEP-LUT', first['evidence'])

    def test_split_zoning_keeps_the_single_generic_option(self):
        result = self.screen('R2', 'R3')
        self.assertEqual(len(result['options']), 1)

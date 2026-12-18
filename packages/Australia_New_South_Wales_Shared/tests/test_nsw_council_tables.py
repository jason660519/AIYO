"""Penrith council tables: land use zones and flood references."""

import unittest
from datetime import date, timedelta

from aiyo_au_nsw_shared.councils.penrith_city_council_shared.flood_references import FLOOD_REFERENCES
from aiyo_au_nsw_shared.councils.penrith_city_council_shared.land_use_table import (
    INSTRUMENT,
    MAX_AGE,
    RETRIEVED_ON,
    URL,
    VERSION_DATE,
    PenrithLandUseTables,
)
from aiyo_au_nsw_shared.functions.land_use import LandUse, land_use


class ZoneTableTests(unittest.TestCase):
    def setUp(self):
        self.tables = PenrithLandUseTables()

    def test_current_zone_table_is_returned(self):
        table = self.tables.zone_table(INSTRUMENT, 'R1', VERSION_DATE)
        self.assertIsNotNone(table)
        self.assertEqual(table.zone, 'R1')
        self.assertEqual(table.url, URL)

    def test_residential_flat_building_is_permitted_in_r1(self):
        table = self.tables.zone_table(INSTRUMENT, 'R1', VERSION_DATE)
        self.assertEqual(land_use(table, 'residential flat building'), LandUse.PERMITTED)

    def test_e2_zone_permits_no_residential_development(self):
        table = self.tables.zone_table(INSTRUMENT, 'E2', VERSION_DATE)
        self.assertEqual(land_use(table, 'dwelling house'), LandUse.PROHIBITED)

    def test_unknown_instrument_returns_nothing(self):
        self.assertIsNone(self.tables.zone_table('Some Other LEP', 'R1', VERSION_DATE))

    def test_unknown_zone_returns_nothing(self):
        self.assertIsNone(self.tables.zone_table(INSTRUMENT, 'Z9', VERSION_DATE))

    def test_date_before_the_instrument_version_returns_nothing(self):
        earlier = date.fromisoformat(VERSION_DATE) - timedelta(days=1)
        self.assertIsNone(self.tables.zone_table(INSTRUMENT, 'R1', earlier.isoformat()))

    def test_date_after_the_stale_window_returns_nothing(self):
        stale = date.fromisoformat(RETRIEVED_ON) + MAX_AGE + timedelta(days=1)
        self.assertIsNone(self.tables.zone_table(INSTRUMENT, 'R1', stale.isoformat()))

    def test_last_valid_day_is_still_accepted(self):
        last_valid = date.fromisoformat(RETRIEVED_ON) + MAX_AGE
        self.assertIsNotNone(self.tables.zone_table(INSTRUMENT, 'R1', last_valid.isoformat()))


class FloodReferenceTests(unittest.TestCase):
    def test_each_region_has_at_least_one_reference(self):
        for region, entries in FLOOD_REFERENCES.items():
            self.assertTrue(entries, f'{region} has no flood reference')

    def test_each_reference_has_id_title_date_and_url(self):
        for entries in FLOOD_REFERENCES.values():
            for entry in entries:
                reference_id, title, published, url = entry
                self.assertTrue(reference_id)
                self.assertTrue(title)
                date.fromisoformat(published)
                self.assertTrue(url.startswith('https://'))

    def test_reference_ids_are_unique(self):
        ids = [entry[0] for entries in FLOOD_REFERENCES.values() for entry in entries]
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == '__main__':
    unittest.main()

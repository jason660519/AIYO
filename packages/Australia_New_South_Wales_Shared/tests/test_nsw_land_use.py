"""Land use classification rules."""

import unittest

from aiyo_au_nsw_shared.functions.land_use import (
    RESIDENTIAL_GROUP,
    LandUse,
    ZoneTable,
    land_use,
)


def table(permitted=(), prohibited=(), unlisted=LandUse.PERMITTED):
    return ZoneTable(
        instrument='Test Instrument', zone='Z1', version_date='2026-01-01', retrieved_on='2026-01-02',
        url='https://example.test', permitted=frozenset(permitted), prohibited=frozenset(prohibited),
        unlisted=unlisted,
    )


class LandUseTests(unittest.TestCase):
    def test_named_term_is_permitted(self):
        self.assertEqual(land_use(table(permitted={'dwelling house'}), 'dwelling house'), LandUse.PERMITTED)

    def test_named_term_is_prohibited(self):
        self.assertEqual(land_use(table(prohibited={'boarding house'}), 'boarding house'), LandUse.PROHIBITED)

    def test_unlisted_use_falls_back_to_the_zone_rule(self):
        self.assertEqual(land_use(table(unlisted=LandUse.PROHIBITED), 'hotel'), LandUse.PROHIBITED)

    def test_residential_group_permits_its_members(self):
        rules = table(permitted={RESIDENTIAL_GROUP})
        self.assertEqual(land_use(rules, 'residential flat building'), LandUse.PERMITTED)

    def test_named_prohibition_outranks_the_permitted_group(self):
        rules = table(permitted={RESIDENTIAL_GROUP}, prohibited={'residential flat building'})
        self.assertEqual(land_use(rules, 'residential flat building'), LandUse.PROHIBITED)

    def test_named_permission_outranks_a_prohibited_group(self):
        rules = table(permitted={'shop top housing'}, prohibited={RESIDENTIAL_GROUP})
        self.assertEqual(land_use(rules, 'shop top housing'), LandUse.PERMITTED)

    def test_empty_tables_return_the_unlisted_rule(self):
        self.assertEqual(land_use(table(), 'dwelling house'), LandUse.PERMITTED)


if __name__ == '__main__':
    unittest.main()

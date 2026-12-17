"""Public data query validation and payload digests."""

import unittest

from aiyo_au_nsw_shared.functions.public_data import (
    ADDRESS_QUERY,
    LOT,
    REFERENCE,
    digest,
    encode,
    validate_address_query,
)


class ValidateAddressQueryTests(unittest.TestCase):
    def test_query_is_normalised_to_upper_case_and_single_spaces(self):
        self.assertEqual(
            validate_address_query('  10 synthetic   ave, sampletown nsw 2750 '),
            '10 SYNTHETIC AVE, SAMPLETOWN NSW 2750',
        )

    def test_empty_query_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_address_query('   ')

    def test_overlong_query_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_address_query('A' * 201)

    def test_double_hyphen_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_address_query('10 -- AVE')

    def test_disallowed_character_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_address_query('10 $ AVE')

    def test_non_string_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_address_query(10)


class PatternTests(unittest.TestCase):
    def test_lot_pattern_accepts_a_lot_and_plan(self):
        self.assertTrue(LOT.fullmatch('10//DP900001'))

    def test_lot_pattern_rejects_a_plain_number(self):
        self.assertIsNone(LOT.fullmatch('900001'))

    def test_reference_pattern_accepts_a_da_number(self):
        self.assertTrue(REFERENCE.fullmatch('DA22/1086'))

    def test_reference_pattern_rejects_a_malformed_number(self):
        self.assertIsNone(REFERENCE.fullmatch('DA22'))

    def test_address_query_pattern_allows_digits_and_letters(self):
        self.assertTrue(ADDRESS_QUERY.fullmatch('64 UNION ROAD PENRITH'))


class DigestTests(unittest.TestCase):
    def test_digest_is_a_sha256_hex_string(self):
        value = digest(encode({'a': 1}))
        self.assertEqual(len(value), 64)
        int(value, 16)

    def test_encoding_sorts_keys_so_digests_are_stable(self):
        self.assertEqual(digest(encode({'b': 2, 'a': 1})), digest(encode({'a': 1, 'b': 2})))

    def test_encoding_rejects_non_finite_numbers(self):
        with self.assertRaises(ValueError):
            encode({'a': float('nan')})


if __name__ == '__main__':
    unittest.main()

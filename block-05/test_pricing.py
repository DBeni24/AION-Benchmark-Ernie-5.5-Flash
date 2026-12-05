"""Behavioural unittest suite for the block-05 ``pricing`` module.

Run with:  python -m unittest test_pricing -v

The suite only exercises the public ``quote`` function (no source/filename
introspection) and is deterministic and network-free.  It is designed so the
correct reference implementation passes while common faulty variants fail:
wrong unit prices, float (rounded) results, missing ``cached <= input`` check,
missing validation, or ``bool`` being accepted as an integer.
"""

import unittest
from decimal import Decimal

from pricing import quote

# Synthetic benchmark unit prices (net cents per token).
NORMAL = Decimal("0.00003")
CACHED = Decimal("0.0000006")
OUTPUT = Decimal("0.00012")


class QuoteNormalTests(unittest.TestCase):
    def test_all_zero(self):
        result = quote(0, 0, 0)
        self.assertIsInstance(result, Decimal)
        self.assertEqual(result, Decimal("0"))

    def test_input_only(self):
        # 100 * 0.00003
        self.assertEqual(quote(100, 0, 0), Decimal("0.003"))

    def test_output_only(self):
        # 100 * 0.00012
        self.assertEqual(quote(0, 100, 0), Decimal("0.012"))

    def test_default_cached_is_zero(self):
        self.assertEqual(quote(100, 50), quote(100, 50, 0))
        # 100*0.00003 + 50*0.00012 = 0.003 + 0.006
        self.assertEqual(quote(100, 50), Decimal("0.009"))

    def test_all_cached(self):
        # cached == input -> every input token is cached: 100 * 0.0000006
        self.assertEqual(quote(100, 0, 100), Decimal("0.00006"))

    def test_mixed(self):
        # (100-30)*0.00003 + 30*0.0000006 + 50*0.00012
        # = 0.0021 + 0.000018 + 0.006 = 0.008118
        self.assertEqual(quote(100, 50, 30), Decimal("0.008118"))

    def test_cached_boundary_equals_input(self):
        # cached == input is allowed (all input cached)
        self.assertEqual(quote(10, 0, 10), Decimal("0.000006"))

    def test_single_token_each(self):
        # 0*0.00003 + 1*0.0000006 + 1*0.00012 = 0.0001206
        self.assertEqual(quote(1, 1, 1), Decimal("0.0001206"))

    def test_large_value_no_float_noise(self):
        # 1_000_000 * 0.00003 = 30 exactly
        self.assertEqual(quote(1000000, 0, 0), Decimal("30"))

    def test_result_is_decimal_not_float(self):
        result = quote(3, 7, 2)
        self.assertIsInstance(result, Decimal)
        self.assertNotIsInstance(result, float)

    def test_no_rounding(self):
        # Exact value has 7 decimal places; a cent-rounded result would differ.
        result = quote(1, 1, 1)
        self.assertEqual(result, Decimal("0.0001206"))
        self.assertNotEqual(result, result.quantize(Decimal("0.01")))

    def test_cached_is_cheaper_than_normal(self):
        # Caching must actually reduce cost versus paying full input price.
        self.assertLess(quote(100, 0, 100), quote(100, 0, 0))

    def test_value_matches_manual_formula(self):
        i, o, c = 12345, 6789, 4321
        expected = (i - c) * NORMAL + c * CACHED + o * OUTPUT
        self.assertEqual(quote(i, o, c), expected)


class QuoteInvalidTests(unittest.TestCase):
    def test_negative_input(self):
        with self.assertRaises(ValueError):
            quote(-1, 0)

    def test_negative_output(self):
        with self.assertRaises(ValueError):
            quote(0, -1)

    def test_negative_cached(self):
        with self.assertRaises(ValueError):
            quote(0, 0, -1)

    def test_cached_greater_than_input(self):
        with self.assertRaises(ValueError):
            quote(5, 0, 6)

    def test_bool_input_rejected(self):
        with self.assertRaises(ValueError):
            quote(True, 0)

    def test_bool_output_rejected(self):
        with self.assertRaises(ValueError):
            quote(0, True)

    def test_bool_cached_rejected(self):
        with self.assertRaises(ValueError):
            quote(0, 0, True)

    def test_false_bool_rejected(self):
        with self.assertRaises(ValueError):
            quote(False, 0)

    def test_float_input_rejected(self):
        with self.assertRaises(ValueError):
            quote(1.0, 0)

    def test_float_output_rejected(self):
        with self.assertRaises(ValueError):
            quote(0, 1.0)

    def test_float_cached_rejected(self):
        with self.assertRaises(ValueError):
            quote(0, 0, 0.0)

    def test_string_rejected(self):
        with self.assertRaises(ValueError):
            quote("1", 0)

    def test_none_rejected(self):
        with self.assertRaises(ValueError):
            quote(None, 0)

    def test_negative_and_cached_over_input(self):
        # Both invalid conditions present -> still ValueError.
        with self.assertRaises(ValueError):
            quote(-5, 0, 10)


if __name__ == "__main__":
    unittest.main()
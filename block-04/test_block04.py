"""Self-tests for the block-04 ledger package (summarize + to_csv).

Run with:  python -m unittest test_block04 -v
These tests are deterministic and network-free.
"""

import unittest
from decimal import Decimal

from ledger import summarize, to_csv


def row(rid, ts, provider, net, status):
    return {
        "id": rid,
        "timestamp": ts,
        "provider": provider,
        "net_huf": net,
        "status": status,
    }


class SummarizeTests(unittest.TestCase):
    def test_empty_rows_returns_empty_dict(self):
        self.assertEqual(summarize([], "2024-01"), {})

    def test_single_provider_with_vat(self):
        rows = [row(1, "2024-01-10", "openai", "100", "success")]
        self.assertEqual(summarize(rows, "2024-01"), {"openai": Decimal("127.00")})

    def test_custom_vat(self):
        rows = [row(1, "2024-01-10", "openai", "100", "success")]
        self.assertEqual(
            summarize(rows, "2024-01", vat=0.0), {"openai": Decimal("100.00")}
        )

    def test_multiple_providers(self):
        rows = [
            row(1, "2024-01-01", "openai", "10", "success"),
            row(2, "2024-01-02", "local", "20", "failed"),
        ]
        result = summarize(rows, "2024-01", vat=0.0)
        self.assertEqual(result, {"openai": Decimal("10.00"), "local": Decimal("20.00")})

    def test_month_filter(self):
        rows = [
            row(1, "2024-01-31", "openai", "10", "success"),
            row(2, "2024-02-01", "openai", "999", "success"),
            row(3, "2023-12-31", "openai", "999", "success"),
        ]
        self.assertEqual(summarize(rows, "2024-01", vat=0.0), {"openai": Decimal("10.00")})

    def test_failed_counts_cancelled_does_not(self):
        rows = [
            row(1, "2024-01-01", "openai", "10", "failed"),
            row(2, "2024-01-02", "openai", "20", "cancelled"),
            row(3, "2024-01-03", "openai", "5", "success"),
        ]
        self.assertEqual(summarize(rows, "2024-01", vat=0.0), {"openai": Decimal("15.00")})

    def test_duplicate_id_first_occurrence_wins(self):
        rows = [
            row(1, "2024-01-01", "openai", "10", "success"),
            row(1, "2024-01-02", "openai", "999", "success"),
        ]
        self.assertEqual(summarize(rows, "2024-01", vat=0.0), {"openai": Decimal("10.00")})

    def test_duplicate_id_first_out_of_month_blocks_later(self):
        # First occurrence is in another month -> id contributes nothing.
        rows = [
            row(1, "2023-12-01", "openai", "10", "success"),
            row(1, "2024-01-02", "openai", "999", "success"),
        ]
        self.assertEqual(summarize(rows, "2024-01", vat=0.0), {})

    def test_decimal_string_amounts(self):
        rows = [row(1, "2024-01-01", "openai", "10.50", "success")]
        self.assertEqual(summarize(rows, "2024-01", vat=0.0), {"openai": Decimal("10.50")})

    def test_round_half_up(self):
        # 0.5 * 1.27 = 0.635 -> 0.64 with ROUND_HALF_UP.
        rows = [row(1, "2024-01-01", "openai", "0.5", "success")]
        self.assertEqual(summarize(rows, "2024-01"), {"openai": Decimal("0.64")})

    def test_negative_amount_raises(self):
        with self.assertRaises(ValueError):
            summarize([row(1, "2024-01-01", "openai", "-1", "success")], "2024-01")

    def test_bad_date_raises(self):
        with self.assertRaises(ValueError):
            summarize([row(1, "2024-13-01", "openai", "1", "success")], "2024-01")

    def test_bad_date_format_raises(self):
        with self.assertRaises(ValueError):
            summarize([row(1, "2024-1-1", "openai", "1", "success")], "2024-01")

    def test_missing_key_raises(self):
        bad = {"id": 1, "timestamp": "2024-01-01", "provider": "openai", "status": "success"}
        with self.assertRaises(ValueError):
            summarize([bad], "2024-01")

    def test_non_decimal_amount_raises(self):
        with self.assertRaises(ValueError):
            summarize([row(1, "2024-01-01", "openai", "abc", "success")], "2024-01")

    def test_negative_vat_raises(self):
        with self.assertRaises(ValueError):
            summarize([], "2024-01", vat=-0.1)

    def test_bad_amount_in_duplicate_row_still_raises(self):
        rows = [
            row(1, "2024-01-01", "openai", "10", "success"),
            row(1, "2024-01-02", "openai", "bad", "success"),
        ]
        with self.assertRaises(ValueError):
            summarize(rows, "2024-01")


class ToCsvTests(unittest.TestCase):
    def test_header_only_for_empty(self):
        self.assertEqual(to_csv({}), "provider,gross_huf\n")

    def test_sorted_and_two_decimals(self):
        summary = {"openai": Decimal("127.00"), "local": Decimal("5.50")}
        self.assertEqual(
            to_csv(summary),
            "provider,gross_huf\nlocal,5.50\nopenai,127.00\n",
        )

    def test_lf_line_endings(self):
        csv_text = to_csv({"a": Decimal("1.00")})
        self.assertNotIn("\r", csv_text)
        self.assertTrue(csv_text.endswith("\n"))

    def test_standard_quoting(self):
        csv_text = to_csv({"a,b": Decimal("1.00")})
        self.assertEqual(csv_text, 'provider,gross_huf\n"a,b",1.00\n')

    def test_rounds_float_input(self):
        self.assertEqual(to_csv({"a": 1.005}), "provider,gross_huf\na,1.01\n")

    def test_roundtrip_with_summarize(self):
        rows = [row(1, "2024-01-01", "openai", "100", "success")]
        summary = summarize(rows, "2024-01")
        self.assertEqual(to_csv(summary), "provider,gross_huf\nopenai,127.00\n")


if __name__ == "__main__":
    unittest.main()
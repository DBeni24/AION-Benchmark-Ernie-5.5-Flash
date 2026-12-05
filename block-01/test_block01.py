"""Self-tests for the block-01 scheduler fix.

Run with:  python -m unittest test_block01 -v
Deterministic and network-free.
"""

import copy
import unittest

from scheduler import pick


def job(jid, priority, cost, state="queued"):
    return {"id": jid, "priority": priority, "cost": cost, "state": state}


class PickTests(unittest.TestCase):
    def test_not_available_returns_none(self):
        jobs = [job(1, 10, 5)]
        self.assertIsNone(pick(jobs, False, 100))

    def test_empty_jobs_returns_none(self):
        self.assertIsNone(pick([], True, 100))

    def test_highest_priority_wins(self):
        jobs = [job("a", 1, 5), job("b", 9, 5), job("c", 3, 5)]
        self.assertEqual(pick(jobs, True, 100), "b")

    def test_tie_keeps_input_order(self):
        jobs = [job("a", 5, 5), job("b", 5, 5), job("c", 5, 5)]
        self.assertEqual(pick(jobs, True, 100), "a")

    def test_only_queued_eligible(self):
        jobs = [job("a", 9, 5, "running"), job("b", 1, 5, "queued")]
        self.assertEqual(pick(jobs, True, 100), "b")

    def test_negative_cost_skipped(self):
        jobs = [job("a", 9, -1), job("b", 1, 5)]
        self.assertEqual(pick(jobs, True, 100), "b")

    def test_non_integer_cost_skipped(self):
        jobs = [job("a", 9, 5.0), job("b", 9, "5"), job("c", 1, 5)]
        self.assertEqual(pick(jobs, True, 100), "c")

    def test_bool_cost_skipped(self):
        jobs = [job("a", 9, True), job("b", 1, 5)]
        self.assertEqual(pick(jobs, True, 100), "b")

    def test_cost_equal_to_remaining_is_eligible(self):
        jobs = [job("a", 5, 100)]
        self.assertEqual(pick(jobs, True, 100), "a")

    def test_cost_greater_than_remaining_skipped(self):
        jobs = [job("a", 9, 101), job("b", 1, 100)]
        self.assertEqual(pick(jobs, True, 100), "b")

    def test_all_filtered_returns_none(self):
        jobs = [job("a", 9, 200), job("b", 5, -3), job("c", 1, 5, "done")]
        self.assertIsNone(pick(jobs, True, 100))

    def test_zero_cost_and_zero_remaining(self):
        jobs = [job("a", 5, 0)]
        self.assertEqual(pick(jobs, True, 0), "a")

    def test_input_not_modified(self):
        jobs = [job("a", 1, 5), job("b", 9, 5), job("c", 3, 50)]
        snapshot = copy.deepcopy(jobs)
        pick(jobs, True, 10)
        self.assertEqual(jobs, snapshot)


if __name__ == "__main__":
    unittest.main()
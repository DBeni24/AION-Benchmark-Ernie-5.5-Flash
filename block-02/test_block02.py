"""Self-tests for the block-02 router.

Run with:  python -m unittest test_block02 -v
Deterministic and network-free (no network calls are made by ``route``).
"""

import copy
import unittest

from router import route


def provider(name, local=False, vision=False, enabled=True, cost=1, quality=1, free_left=0):
    return {
        "name": name,
        "local": local,
        "vision": vision,
        "enabled": enabled,
        "cost": cost,
        "quality": quality,
        "free_left": free_left,
    }


def task(private=False, vision=False, max_cost=100, min_quality=0):
    return {
        "private": private,
        "vision": vision,
        "max_cost": max_cost,
        "min_quality": min_quality,
    }


class RouteTests(unittest.TestCase):
    def test_lowest_cost_wins(self):
        providers = [provider("a", cost=5), provider("b", cost=2), provider("c", cost=9)]
        self.assertEqual(route(task(), providers), "b")

    def test_tie_cost_higher_quality_wins(self):
        providers = [provider("a", cost=2, quality=1), provider("b", cost=2, quality=5)]
        self.assertEqual(route(task(), providers), "b")

    def test_tie_cost_and_quality_name_ascending(self):
        providers = [provider("zeta", cost=2, quality=3), provider("alpha", cost=2, quality=3)]
        self.assertEqual(route(task(), providers), "alpha")

    def test_disabled_excluded(self):
        providers = [provider("a", enabled=False, cost=1), provider("b", cost=5)]
        self.assertEqual(route(task(), providers), "b")

    def test_private_excludes_non_local(self):
        providers = [provider("remote", local=False, cost=1), provider("local", local=True, cost=5)]
        self.assertEqual(route(task(private=True), providers), "local")

    def test_private_only_non_local_returns_none(self):
        providers = [provider("remote", local=False, cost=1)]
        self.assertIsNone(route(task(private=True), providers))

    def test_vision_excludes_blind(self):
        providers = [provider("blind", vision=False, cost=1), provider("seer", vision=True, cost=5)]
        self.assertEqual(route(task(vision=True), providers), "seer")

    def test_cost_above_max_excluded(self):
        providers = [provider("pricey", cost=50), provider("cheap", cost=10)]
        self.assertEqual(route(task(max_cost=20), providers), "cheap")

    def test_quality_below_min_excluded(self):
        providers = [provider("low", quality=1, cost=1), provider("high", quality=8, cost=5)]
        self.assertEqual(route(task(min_quality=5), providers), "high")

    def test_free_nonlocal_no_quota_excluded(self):
        providers = [
            provider("freebie", local=False, cost=0, free_left=0),
            provider("paid", local=False, cost=3, free_left=0),
        ]
        self.assertEqual(route(task(), providers), "paid")

    def test_free_nonlocal_with_quota_included(self):
        providers = [
            provider("freebie", local=False, cost=0, free_left=5),
            provider("paid", local=False, cost=3, free_left=0),
        ]
        self.assertEqual(route(task(), providers), "freebie")

    def test_free_local_no_quota_still_ok(self):
        providers = [provider("homelocal", local=True, cost=0, free_left=0)]
        self.assertEqual(route(task(), providers), "homelocal")

    def test_nonfree_nonlocal_no_quota_ok(self):
        providers = [provider("paid", local=False, cost=3, free_left=0)]
        self.assertEqual(route(task(), providers), "paid")

    def test_no_eligible_returns_none(self):
        providers = [provider("a", enabled=False), provider("b", cost=999)]
        self.assertIsNone(route(task(max_cost=10), providers))

    def test_empty_providers_returns_none(self):
        self.assertIsNone(route(task(), []))

    def test_input_not_modified(self):
        providers = [provider("a", cost=5), provider("b", cost=2, quality=9)]
        snapshot = copy.deepcopy(providers)
        t = task()
        t_snapshot = copy.deepcopy(t)
        route(t, providers)
        self.assertEqual(providers, snapshot)
        self.assertEqual(t, t_snapshot)


if __name__ == "__main__":
    unittest.main()
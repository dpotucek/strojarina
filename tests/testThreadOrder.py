#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Thread ordering shared by every place the app lists threads."""
import unittest

from flask_app import app
from thread_order import sort_key, thread_rank


class TestThreadRank(unittest.TestCase):
    def test_groups(self):
        self.assertEqual(thread_rank('M6 Coarse'), 0)          # metric
        self.assertEqual(thread_rank('M10x1 Fine'), 0)
        self.assertEqual(thread_rank('4-40 UNC'), 1)           # numbered imperial
        self.assertEqual(thread_rank('1/4 UNC'), 1)            # fractional
        self.assertEqual(thread_rank('1 1/8'), 1)              # bare fractional
        self.assertEqual(thread_rank('2 BA'), 1)               # BA suffix
        self.assertEqual(thread_rank('1/8 WHIT'), 1)
        self.assertEqual(thread_rank('3/8 GAS'), 1)
        self.assertEqual(thread_rank('12MM SPARK'), 1)
        self.assertEqual(thread_rank('-5 THURY'), 2)           # lathe families
        self.assertEqual(thread_rank('K HOLTZ'), 2)
        self.assertEqual(thread_rank('23 WALTH'), 2)           # bare number codes
        self.assertEqual(thread_rank('0 PEND'), 2)
        self.assertEqual(thread_rank(''), 2)

    def test_sort_key_prefers_group_over_diameter(self):
        """A huge metric thread sorts before a tiny imperial one."""
        big_metric = {'name': 'M100', 'diameter_mm': 100.0}
        tiny_imperial = {'name': '1 WALTH', 'diameter_mm': 0.35}
        self.assertLess(sort_key(big_metric), sort_key(tiny_imperial))


class TestApiThreadListsAreOrdered(unittest.TestCase):
    """Every API listing orders metric first, then imperial, then others."""

    def setUp(self):
        self.client = app.test_client()

    @staticmethod
    def _ranks(payload):
        return [thread_rank(item['name']) for item in payload]

    def test_find_thread_result_order(self):
        data = self.client.post(
            '/api/find-thread',
            json={'value': 6.35, 'units': 'mm', 'criterion': 'diameter'},
        ).get_json()
        ranks = self._ranks(data['threads'])
        self.assertEqual(ranks, sorted(ranks))
        # and really non-empty: 1/4 inch family
        self.assertGreater(data['count'], 0)

    def test_differential_lists_ordered(self):
        data = self.client.post(
            '/api/differential',
            json={'pozadovane_stoupani': 20, 'jednotky': 'in'},
        ).get_json()
        ranks = self._ranks(data['threads'])
        self.assertEqual(ranks, sorted(ranks))

    def test_tapping_drill_page_inch_group_ordered(self):
        from app.api.threads import get_tapping_drill_page_data
        data = get_tapping_drill_page_data()
        ranks = self._ranks(data['inch_threads'])
        self.assertEqual(ranks, sorted(ranks))
        self.assertEqual(ranks[0], 1)   # imperial before others

if __name__ == "__main__":
    unittest.main()

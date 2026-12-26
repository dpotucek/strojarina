#!/usr/bin/python

# -*- coding: utf-8 -*-
"""
Unit tests for plochyNaHrideli module.

Reference values are computed from the cross-section geometry:
  flat    h = R - sqrt(R^2 - (w/2)^2)
  square  a = D/sqrt(2),  h = R - a/2
  custom  h = R - a/2
"""

import math
import unittest
from plochyNaHrideli import PlochyNaHrideli, hloubka_plosky, hloubka_ctverce


class TestPlochyNaHrideli(unittest.TestCase):

    def setUp(self):
        self.pnh = PlochyNaHrideli()

    def test_hloubka_plosky_class(self):
        # Use case 1: Standard shaft with flat -> 12.5 - sqrt(156.25 - 12.25) = 0.5
        result = self.pnh.hloubka_plosky(25, 7)
        self.assertAlmostEqual(result, 0.50, places=2)

        # Use case 2: Small shaft, narrow flat
        result = self.pnh.hloubka_plosky(20, 5)
        self.assertAlmostEqual(result, 0.32, places=2)

        # Use case 3: Large shaft, wide flat
        result = self.pnh.hloubka_plosky(30, 10)
        self.assertAlmostEqual(result, 0.86, places=2)

        # Use case 4: Small diameter, narrow flat
        result = self.pnh.hloubka_plosky(15, 4)
        self.assertAlmostEqual(result, 0.27, places=2)

        # Use case 5: Medium large shaft
        result = self.pnh.hloubka_plosky(35, 12)
        self.assertAlmostEqual(result, 1.06, places=2)

        # Use case 6: Large shaft, medium flat
        result = self.pnh.hloubka_plosky(50, 15)
        self.assertAlmostEqual(result, 1.15, places=2)

        # Flat as wide as the shaft -> depth equals radius
        result = self.pnh.hloubka_plosky(20, 20)
        self.assertAlmostEqual(result, 10.0, places=6)

        # Flat wider than the shaft is impossible
        with self.assertRaises(ValueError):
            self.pnh.hloubka_plosky(20, 21)

    def test_hloubka_ctverce_class(self):
        # Use case 1: Standard 25mm shaft -> a = 17.6777, h = 12.5 - 8.8388 = 3.6612
        hloubka, delka = self.pnh.hloubka_ctverce(25)
        self.assertAlmostEqual(hloubka, 3.6612, places=3)
        self.assertAlmostEqual(delka, 17.6777, places=3)

        # Use case 2: Small 20mm shaft
        hloubka, delka = self.pnh.hloubka_ctverce(20)
        self.assertAlmostEqual(hloubka, 2.9289, places=3)
        self.assertAlmostEqual(delka, 14.1421, places=3)

        # Use case 3: Large 40mm shaft
        hloubka, delka = self.pnh.hloubka_ctverce(40)
        self.assertAlmostEqual(hloubka, 5.8579, places=3)
        self.assertAlmostEqual(delka, 28.2843, places=3)

        # Use case 4: Small 15mm shaft
        hloubka, delka = self.pnh.hloubka_ctverce(15)
        self.assertAlmostEqual(hloubka, 2.1967, places=3)
        self.assertAlmostEqual(delka, 10.6066, places=3)

        # Use case 5: Medium 35mm shaft
        hloubka, delka = self.pnh.hloubka_ctverce(35)
        self.assertAlmostEqual(hloubka, 5.1256, places=3)
        self.assertAlmostEqual(delka, 24.7487, places=3)

        # Use case 6: Large 50mm shaft
        hloubka, delka = self.pnh.hloubka_ctverce(50)
        self.assertAlmostEqual(hloubka, 7.3223, places=3)
        self.assertAlmostEqual(delka, 35.3553, places=3)

        # Depth is a fixed fraction of the diameter: R * (1 - 1/sqrt(2))
        for d in (10, 25, 60, 100):
            h, _ = self.pnh.hloubka_ctverce(d)
            self.assertAlmostEqual(h, d * (1 - 1 / math.sqrt(2)) / 2, places=9)

    def test_hloubka_ctverce_custom_class(self):
        # Square on the axis with a given edge: h = R - a/2
        self.assertAlmostEqual(self.pnh.hloubka_ctverce_custom(25, 15), 5.0, places=6)
        self.assertAlmostEqual(self.pnh.hloubka_ctverce_custom(25, 10), 7.5, places=6)
        self.assertAlmostEqual(self.pnh.hloubka_ctverce_custom(30, 15), 7.5, places=6)
        self.assertAlmostEqual(self.pnh.hloubka_ctverce_custom(20, 12.5), 3.75, places=6)

        # Edge equal to the diameter -> zero depth (square circumscribes the shaft)
        self.assertAlmostEqual(self.pnh.hloubka_ctverce_custom(25, 25), 0.0, places=6)

        # Edge longer than the diameter is rejected
        with self.assertRaises(ValueError):
            self.pnh.hloubka_ctverce_custom(25, 26)

        # The maximum square is the special case a = D/sqrt(2)
        max_depth, edge = self.pnh.hloubka_ctverce(25)
        self.assertAlmostEqual(self.pnh.hloubka_ctverce_custom(25, edge), max_depth, places=9)

    def test_hloubka_plosky_function(self):
        # Use case 1: Standard shaft with flat
        result = hloubka_plosky(25, 7)
        self.assertAlmostEqual(result, 0.50, places=2)

        # Use case 2: Small shaft, narrow flat
        result = hloubka_plosky(20, 5)
        self.assertAlmostEqual(result, 0.32, places=2)

        # Use case 3: Large shaft, wide flat
        result = hloubka_plosky(30, 10)
        self.assertAlmostEqual(result, 0.86, places=2)

        # Use case 4: Very small shaft
        result = hloubka_plosky(12, 3)
        self.assertAlmostEqual(result, 0.19, places=2)

        # Use case 5: Medium shaft, narrow flat
        result = hloubka_plosky(40, 8)
        self.assertAlmostEqual(result, 0.40, places=2)

        # Use case 6: Large shaft, wide flat
        result = hloubka_plosky(60, 20)
        self.assertAlmostEqual(result, 1.72, places=2)

    def test_hloubka_ctverce_function(self):
        # Use case 1: Standard 25mm shaft
        result = hloubka_ctverce(25)
        self.assertAlmostEqual(result, 3.6612, places=3)

        # Use case 2: Small 20mm shaft
        result = hloubka_ctverce(20)
        self.assertAlmostEqual(result, 2.9289, places=3)

        # Use case 3: Large 40mm shaft
        result = hloubka_ctverce(40)
        self.assertAlmostEqual(result, 5.8579, places=3)

        # Use case 4: Very small 12mm shaft
        result = hloubka_ctverce(12)
        self.assertAlmostEqual(result, 1.7574, places=3)

        # Use case 5: Medium large 45mm shaft
        result = hloubka_ctverce(45)
        self.assertAlmostEqual(result, 6.5901, places=3)

        # Use case 6: Large 60mm shaft
        result = hloubka_ctverce(60)
        self.assertAlmostEqual(result, 8.7868, places=3)


if __name__ == '__main__':
    unittest.main()

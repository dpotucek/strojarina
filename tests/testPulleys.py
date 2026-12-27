#!/usr/bin/python

# -*- coding: utf-8 -*-
"""
Unit tests for pulleys module.
"""

import unittest
from pulleys import calculate2_pulleys, calculate_compound_pulleys, find_driven_diameter

class TestPulleys(unittest.TestCase):

    def test_calculate2_pulleys(self):
        # Use case 1: Original test - standard motor setup
        rpm, length = calculate2_pulleys(1450, 10, 18, 65)
        self.assertAlmostEqual(rpm, 805.6, places=1)
        self.assertAlmostEqual(length, 174.2, places=1)
        
        # Use case 2: Smaller setup
        rpm, length = calculate2_pulleys(1200, 8, 15, 50)
        self.assertAlmostEqual(rpm, 640.0, places=1)
        self.assertAlmostEqual(length, 136.4, places=1)
        
        # Use case 3: Larger setup
        rpm, length = calculate2_pulleys(1800, 12, 20, 80)
        self.assertAlmostEqual(rpm, 1080.0, places=1)
        self.assertAlmostEqual(length, 210.5, places=1)
        
        # Use case 4: Slow speed setup
        rpm, length = calculate2_pulleys(900, 6, 12, 40)
        self.assertAlmostEqual(rpm, 450.0, places=1)
        self.assertAlmostEqual(length, 108.5, places=1)
        
        # Use case 5: High speed setup
        rpm, length = calculate2_pulleys(2400, 15, 25, 100)
        self.assertAlmostEqual(rpm, 1440.0, places=1)
        self.assertAlmostEqual(length, 263.1, places=1)
        
        # Use case 6: Small pulleys
        rpm, length = calculate2_pulleys(1000, 5, 10, 30)
        self.assertAlmostEqual(rpm, 500.0, places=1)
        self.assertAlmostEqual(length, 83.8, places=1)

    def test_find_driven_diameter(self):
        # Use case 1: Same speed (1:1 ratio)
        result = find_driven_diameter(1450, 1450, 10)
        self.assertEqual(result, 10)
        
        # Use case 2: Original test - reduction
        result = find_driven_diameter(1450, 805, 10)
        self.assertAlmostEqual(result, 18.01, places=1)
        
        # Use case 3: Half speed reduction
        result = find_driven_diameter(1200, 600, 8)
        self.assertAlmostEqual(result, 16.0, places=1)
        
        # Use case 4: Half speed, larger pulleys
        result = find_driven_diameter(1800, 900, 12)
        self.assertAlmostEqual(result, 24.0, places=1)
        
        # Use case 5: Large reduction (4:1)
        result = find_driven_diameter(1600, 400, 10)
        self.assertAlmostEqual(result, 40.0, places=1)
        
        # Use case 6: Speed increase (overdrive)
        result = find_driven_diameter(1000, 2000, 5)
        self.assertAlmostEqual(result, 2.5, places=1)


    def test_compound_pulleys(self):
        # 1450 RPM, d1=10 -> d2=20 halves the speed; d3=8 -> d4=16 halves it again
        n2, n4, ratio, L1, L2 = calculate_compound_pulleys(1450, 10, 20, 8, 16, 65, 45)
        self.assertAlmostEqual(n2, 725.0, places=6)
        self.assertAlmostEqual(n4, 362.5, places=6)
        self.assertAlmostEqual(ratio, 4.0, places=6)
        # stage lengths match the two-pulley formula for the same pair
        _, expected1 = calculate2_pulleys(1450, 10, 20, 65)
        _, expected2 = calculate2_pulleys(725, 8, 16, 45)
        self.assertAlmostEqual(L1, expected1, places=6)
        self.assertAlmostEqual(L2, expected2, places=6)

    def test_compound_speed_increase(self):
        n2, n4, ratio, _, _ = calculate_compound_pulleys(1000, 20, 10, 16, 8, 50, 50)
        self.assertAlmostEqual(n2, 2000.0, places=6)
        self.assertAlmostEqual(n4, 4000.0, places=6)
        self.assertAlmostEqual(ratio, 0.25, places=6)

    def test_compound_ratio_identity(self):
        n2, n4, ratio, _, _ = calculate_compound_pulleys(1500, 8, 12, 9, 18, 40, 60)
        self.assertAlmostEqual(ratio, 1500 / n4, places=6)
        self.assertAlmostEqual(n2, 1500 * 8 / 12, places=6)

    def test_compound_rejects_non_positive(self):
        for args in ((0, 10, 20, 8, 16, 65, 45),
                     (1450, 0, 20, 8, 16, 65, 45),
                     (1450, 10, 20, 8, 16, -1, 45)):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    calculate_compound_pulleys(*args)

if __name__ == '__main__':
    unittest.main()
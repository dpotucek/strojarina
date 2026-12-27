#!/usr/bin/python

# -*- coding: utf-8 -*-
"""
Unit tests for sineBar module.
"""

import unittest
from sineBar import (calculate_link_sine_bar, calculate_contact_sine_bar,
                     validate_sine_bar_geometry)

class TestSineBar(unittest.TestCase):

    def test_calculate_link_sine_bar(self):
        # Use case 1: Original test - 10°, 0.375" cylinder, 3" distance
        import unittest.mock
        with unittest.mock.patch('sineBar.tools.num_usr_in', return_value=3):
            result = calculate_link_sine_bar(10, 0.375)
            self.assertAlmostEqual(result, 0.8979, places=3)
            self.assertIsInstance(result, float)
        
        # Use case 2: Larger angle - 15°, 0.5" cylinder, 4" distance
        with unittest.mock.patch('sineBar.tools.num_usr_in', return_value=4):
            result = calculate_link_sine_bar(15, 0.5)
            self.assertAlmostEqual(result, 1.5442, places=3)
        
        # Use case 3: Smaller angle - 5°, 0.25" cylinder, 2" distance
        with unittest.mock.patch('sineBar.tools.num_usr_in', return_value=2):
            result = calculate_link_sine_bar(5, 0.25)
            self.assertAlmostEqual(result, 0.4245, places=3)
        
        # Use case 4: Large angle - 20°, 0.75" cylinder, 5" distance
        with unittest.mock.patch('sineBar.tools.num_usr_in', return_value=5):
            result = calculate_link_sine_bar(20, 0.75)
            self.assertAlmostEqual(result, 2.4865, places=3)
        
        # Use case 5: Medium angle - 7.5°, 0.3" cylinder, 2.5" distance
        with unittest.mock.patch('sineBar.tools.num_usr_in', return_value=2.5):
            result = calculate_link_sine_bar(7.5, 0.3)
            self.assertAlmostEqual(result, 0.6270, places=3)
        
        # Use case 6: Different setup - 12°, 0.4" cylinder, 3.5" distance
        with unittest.mock.patch('sineBar.tools.num_usr_in', return_value=3.5):
            result = calculate_link_sine_bar(12, 0.4)
            self.assertAlmostEqual(result, 1.1317, places=3)

    def test_calculate_contact_sine_bar(self):
        # Use case 1: Original test - 1.5°, 0.75" cylinder
        result = calculate_contact_sine_bar(1.5, 0.75)
        self.assertAlmostEqual(result, 0.7306, places=3)
        
        # Use case 2: Larger angle and cylinder - 5°, 1.0" cylinder
        result = calculate_contact_sine_bar(5.0, 1.0)
        self.assertAlmostEqual(result, 0.9164, places=3)
        
        # Use case 3: Even larger - 10°, 2.0" cylinder
        result = calculate_contact_sine_bar(10.0, 2.0)
        self.assertAlmostEqual(result, 1.6793, places=3)
        
        # Use case 4: Medium angle, small cylinder - 2.5°, 0.5" cylinder
        result = calculate_contact_sine_bar(2.5, 0.5)
        self.assertAlmostEqual(result, 0.4787, places=3)
        
        # Use case 5: Large angle - 15°, 3.0" cylinder
        result = calculate_contact_sine_bar(15.0, 3.0)
        self.assertAlmostEqual(result, 2.3073, places=3)
        
        # Use case 6: Very small angle - 0.5°, 0.25" cylinder
        result = calculate_contact_sine_bar(0.5, 0.25)
        self.assertAlmostEqual(result, 0.2478, places=3)


    def test_validate_geometry_accepts_valid_setups(self):
        # simple non-overlapping link-method setup
        validate_sine_bar_geometry(15.0, 20.0, 30.4421, 40.0)
        # touching rollers = contact method, allowed
        validate_sine_bar_geometry(15.0, 20.0, 15.3818, 17.6909)

    def test_validate_geometry_rejects_overlap(self):
        for angle, d1, d2, dist in ((15.0, 20.0, 60.0, 30.0),
                                    (10.0, 40.0, 60.0, 45.0)):
            with self.subTest(args=(angle, d1, d2, dist)):
                with self.assertRaises(ValueError) as ctx:
                    validate_sine_bar_geometry(angle, d1, d2, dist)
                self.assertIn('overlap', str(ctx.exception))

    def test_validate_geometry_rejects_bad_angle_and_diameters(self):
        with self.assertRaises(ValueError):
            validate_sine_bar_geometry(0, 20, 15, 40)
        with self.assertRaises(ValueError):
            validate_sine_bar_geometry(95, 20, 15, 40)
        with self.assertRaises(ValueError):
            validate_sine_bar_geometry(15, 0, 15, 40)
        with self.assertRaises(ValueError):
            validate_sine_bar_geometry(15, 20, -1, 40)


if __name__ == '__main__':
    unittest.main()
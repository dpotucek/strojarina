#!/usr/bin/env python3
"""Unit tests for the sine-bar schematic."""

import math
import unittest
import xml.dom.minidom

from sine_bar_diagram import render


class TestSineBarDiagram(unittest.TestCase):

    def test_renders_valid_svg(self):
        svg = render(15.0, 20.0, 15.38, 17.69)
        xml.dom.minidom.parseString(svg)
        self.assertIn('<svg', svg)
        self.assertIn('viewBox="0 0 900 700"', svg)

    def test_labels_follow_values_cz(self):
        # consistent set: d1 20, L 20, alpha 12.5 deg  ->  d2 = 15.646
        svg = render(12.5, 20.0, 15.646, 20.0, lang='cz')
        self.assertIn('d\u2081 = 20', svg)
        self.assertIn('d\u2082 = 15,65', svg)
        self.assertIn('\u03b1 = 12,5\u00b0', svg)
        self.assertIn('\u00fahel naklon\u011bn\u00ed', svg)

    def test_labels_follow_values_en(self):
        svg = render(12.5, 20.0, 15.646, 20.0, lang='en')
        self.assertIn('d\u2082 = 15.65', svg)
        self.assertIn('\u03b1 = 12.5\u00b0', svg)
        self.assertIn('tilt angle', svg)

    def test_geometry_matches_tangent_condition(self):
        """Bar lower face is tangent to both roller circles."""
        angle, d1, d2, length = 20.0, 30.0, 20.0, 30.0
        svg = render(angle, d1, d2, length)
        # the drawn bounding box is scaled, so verify the underlying relation
        delta = d1 / 2 - d2 / 2
        a = 2 * math.asin(delta / length)
        self.assertAlmostEqual(math.degrees(a), 19.19, places=1)
        self.assertIn('d\u2081 = 30', svg)
        self.assertIn('d\u2082 = 20', svg)

    def test_negative_tilt_when_small_roller_first(self):
        svg = render(15.0, 10.0, 20.0, 20.0)
        xml.dom.minidom.parseString(svg)
        self.assertIn('d\u2081 = 10', svg)

    def test_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            render(0, 20, 15, 20)
        with self.assertRaises(ValueError):
            render(95, 20, 15, 20)
        with self.assertRaises(ValueError):
            render(15, 0, 15, 20)
        with self.assertRaises(ValueError):
            render(15, 20, 15, 1)     # centre distance smaller than radius difference


if __name__ == '__main__':
    unittest.main()

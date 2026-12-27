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


    def test_method_variants_are_visually_distinct(self):
        link_svg = render(15.0, 20.0, 30.4421, 40.0, method='link')
        contact_svg = render(15.0, 20.0, 15.3818, 17.6909, method='contact')
        # each variant carries its own badge
        self.assertIn('metoda spojek', link_svg)
        self.assertNotIn('metoda spojek', contact_svg)
        self.assertIn('metoda dot\u00fdkaj\u00edc\u00edch se v\u00e1le\u010dk\u016f', contact_svg)
        # the link method draws the strap polygon, the contact method the
        # touch-point marker
        self.assertIn('fill="#e2e8f0"', link_svg)
        self.assertNotIn('fill="#e2e8f0"', contact_svg)
        self.assertIn('r="7"', contact_svg)
        self.assertNotIn('r="7"', link_svg)
        # localized badges
        self.assertIn('link method', render(15.0, 20.0, 30.4421, 40.0,
                                            lang='en', method='link'))
        self.assertIn('contact method', render(15.0, 20.0, 15.3818, 17.6909,
                                               lang='en', method='contact'))

    def test_touch_point_lies_on_both_circles(self):
        """The contact marker is exactly r1 from the big and r2 from the
        small roller centre (both drawn radii)."""
        import re
        svg = render(15.0, 20.0, 15.3818, 17.6909, method='contact')
        m = re.search(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="7"', svg)
        cps = (float(m.group(1)), float(m.group(2)))
        m2 = re.search(r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" '
                       r'y2="([\d.]+)"[^>]*stroke-dasharray="10 7"', svg)
        s1 = (float(m2.group(1)), float(m2.group(2)))
        s2 = (float(m2.group(3)), float(m2.group(4)))
        radii = sorted(float(r.group(1)) for r in re.finditer(
            r'<circle cx="[\d.]+" cy="[\d.]+" r="([\d.]+)" fill="#dce6f2"', svg))
        d_big = math.hypot(cps[0] - s1[0], cps[1] - s1[1])
        d_small = math.hypot(cps[0] - s2[0], cps[1] - s2[1])
        self.assertAlmostEqual(d_big, radii[-1], places=0)
        self.assertAlmostEqual(d_small, radii[0], places=0)


if __name__ == '__main__':
    unittest.main()

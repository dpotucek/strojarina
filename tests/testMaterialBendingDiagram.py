#!/usr/bin/env python3
"""Unit tests for the material-bending SVG schematic."""

import unittest
import xml.dom.minidom

from material_bending_diagram import render, _x_factor


class TestMaterialBendingDiagram(unittest.TestCase):

    def test_svg_is_valid_xml(self):
        svg = render(76, 3, 90)
        xml.dom.minidom.parseString(svg)
        self.assertTrue(svg.startswith('<svg'))
        self.assertTrue(svg.rstrip().endswith('</svg>'))

    def test_labels_match_parameters(self):
        svg = render(76, 3, 90, lang='cz')
        self.assertIn('R = 76', svg)
        self.assertIn('t = 3', svg)
        self.assertIn('\u03b2 = 90\u00b0', svg)
        self.assertIn('neutr\u00e1ln\u00ed osa', svg)

    def test_english_labels_and_decimal_point(self):
        svg = render(20, 1.5, 45, lang='en')
        self.assertIn('neutral axis', svg)
        self.assertIn('t = 1.5', svg)
        self.assertIn('R = 20', svg)
        self.assertIn('\u03b2 = 45\u00b0', svg)
        self.assertNotIn('neutr\u00e1ln\u00ed', svg)

    def test_czech_decimal_comma(self):
        svg = render(20, 1.5, 45, lang='cz')
        self.assertIn('t = 1,5', svg)

    def test_formula_line_with_escaping(self):
        svg = render(76, 3, 90)
        self.assertIn('L = \u03b2(rad)', svg)
        self.assertIn('&lt;', svg)          # escaped < in the text
        self.assertIn('&gt;', svg)

    def test_x_factor_rules(self):
        self.assertAlmostEqual(_x_factor(3.0, 3.0), 0.3333 * 3.0)   # R < 2t
        self.assertAlmostEqual(_x_factor(9.0, 3.0), 0.4 * 3.0)      # 2t < R < 4t
        self.assertAlmostEqual(_x_factor(30.0, 3.0), 0.5 * 3.0)     # R > 4t

    def test_angle_variants_do_not_crash(self):
        for beta in (1, 30, 45, 90, 135, 180):
            with self.subTest(beta=beta):
                svg = render(30, 2, beta)
                xml.dom.minidom.parseString(svg)

    def test_thin_sheet_large_radius(self):
        svg = render(200, 0.5, 90)
        xml.dom.minidom.parseString(svg)
        self.assertIn('t = 0,5', svg)


if __name__ == '__main__':
    unittest.main()

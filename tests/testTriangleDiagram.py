#!/usr/bin/env python3
"""Unit tests for the triangle diagram renderer and the triangle API diagrams."""

import unittest

from triangle_diagram import fmt, render


class TestTriangleDiagram(unittest.TestCase):

    def test_fmt_significant_digits(self):
        self.assertEqual(fmt(110.0, 3, "cz"), "110")      # trailing zeros of an integer stay
        self.assertEqual(fmt(10.0, 3, "en"), "10")
        self.assertEqual(fmt(0.5, 3, "cz"), "0,5")
        self.assertEqual(fmt(0.5, 3, "en"), "0.5")
        self.assertEqual(fmt(36.87, 3, "cz"), "36,9")
        self.assertEqual(fmt(0.0, 3, "cz"), "0")

    def test_render_has_all_labels(self):
        svg = render({'A': 3.0, 'B': 4.0, 'C': 5.0},
                     {'alpha': 36.87, 'beta': 53.13, 'gamma': 90.0},
                     given=('A', 'B'), lang='cz', kind='right')
        for tok in ('A = 3', 'B = 4', 'C = 5', '\u03b1 = 36,9\u00b0',
                    '\u03b2 = 53,1\u00b0', '\u03b3 = 90\u00b0'):
            self.assertIn(tok, svg)
        self.assertIn('C\u00b2 = A\u00b2 + B\u00b2', svg)

    def test_given_values_are_highlighted(self):
        svg = render({'A': 3.0, 'B': 4.0, 'C': 5.0},
                     {'alpha': 36.87, 'beta': 53.13, 'gamma': 90.0},
                     given=('A',), lang='en', kind='right')
        self.assertIn('fill="#1d4ed8">A = 3', svg)
        self.assertNotIn('fill="#1d4ed8">B = 4', svg)
        self.assertIn('fill="#16233a">B = 4', svg)

    def test_english_decimal_separator(self):
        svg = render({'A': 5.0, 'B': 6.0, 'C': 7.0},
                     {'alpha': 44.4, 'beta': 57.1, 'gamma': 78.5},
                     given=('A', 'B', 'C'), lang='en', kind='general')
        self.assertIn('\u03b1 = 44.4\u00b0', svg)
        self.assertIn('entered value', svg)

    def test_symbol_only_sketch(self):
        svg = render(lang='cz', kind='general')
        self.assertIn('>A<', svg)
        self.assertIn('>\u03b1<', svg)
        self.assertNotIn('= 5', svg)
        self.assertNotIn('zadan\u00e1 hodnota', svg)

    def test_general_formulas(self):
        svg = render({'A': 5.0, 'B': 6.0, 'C': 7.0},
                     {'alpha': 44.4, 'beta': 57.1, 'gamma': 78.5},
                     lang='cz', kind='general')
        self.assertIn('A / sin \u03b1 = B / sin \u03b2 = C / sin \u03b3', svg)
        self.assertIn('cos \u03b1', svg)

    def test_degenerate_triangle_does_not_crash(self):
        svg = render({'A': 1.0, 'B': 1.0, 'C': 1.999},
                     {'alpha': 89.9, 'beta': 89.9, 'gamma': 0.2},
                     lang='cz', kind='general')
        self.assertTrue(svg.startswith('<svg'))
        self.assertTrue(svg.rstrip().endswith('</svg>'))

    def test_czech_default_is_czech(self):
        svg = render({'A': 3.0, 'B': 4.0, 'C': 5.0},
                     {'alpha': 36.87, 'beta': 53.13, 'gamma': 90.0})
        self.assertIn('zadan\u00e1 hodnota', svg)


if __name__ == "__main__":
    unittest.main()

    def test_isosceles_render_labels_and_formulas(self):
        svg = render({'A': 5.0, 'B': 5.0, 'C': 6.0},
                     {'alpha': 53.13, 'beta': 53.13, 'gamma': 73.74},
                     given=('A', 'C'), lang='cz', kind='isosceles')
        self.assertIn('A = 5', svg)
        self.assertIn('B = 5', svg)
        self.assertIn('C = 6', svg)
        self.assertIn('\u03b3 = 73,7\u00b0', svg)
        self.assertIn('A = B', svg)
        self.assertIn('(180\u00b0 \u2212 \u03b3) / 2', svg)

    def test_isosceles_symbol_sketch(self):
        svg = render(lang='en', kind='isosceles')
        self.assertIn('>A<', svg)
        self.assertIn('\u03b3', svg)
        self.assertNotIn('= 5', svg)
        self.assertNotIn('entered value', svg)


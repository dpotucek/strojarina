#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit tests for shaft_polygons - regular polygons on a round shaft.

Reference geometry (n-gon on the axis):
  a = 2 Rc sin(pi/n);  max profile: Rc = R -> a = D sin(pi/n),
  h = R (1 - cos(pi/n));  given edge: inradius = a / (2 tan(pi/n)),
  h = R - inradius;  max edge = D tan(pi/n).
"""

import math
import unittest

from shaft_polygons import POLYGONS, ShaftPolygon, polygon_by_id


class TestShaftPolygon(unittest.TestCase):

    def setUp(self):
        self.sp = ShaftPolygon()

    def test_max_square_matches_old_formulas(self):
        """n = 4 must reproduce the square calculator exactly."""
        res = self.sp.max_polygon(4, 25)
        self.assertAlmostEqual(res['edge_length'], 25 / math.sqrt(2), places=9)
        self.assertAlmostEqual(res['depth'], 12.5 - 25 / math.sqrt(2) / 2, places=9)
        self.assertAlmostEqual(res['across_flats'], 25 / math.sqrt(2), places=9)

    def test_max_hexagon(self):
        res = self.sp.max_polygon(6, 25)
        self.assertAlmostEqual(res['edge_length'], 12.5, places=9)     # D/2
        self.assertAlmostEqual(res['depth'], 12.5 * (1 - math.cos(math.pi / 6)), places=9)
        self.assertAlmostEqual(res['across_flats'], 25 * math.cos(math.pi / 6), places=9)

    def test_max_polygon_general(self):
        for sides in (3, 5, 6, 8, 12):
            res = self.sp.max_polygon(sides, 30)
            self.assertAlmostEqual(res['edge_length'], 30 * math.sin(math.pi / sides), places=9)
            self.assertAlmostEqual(res['depth'], 15 * (1 - math.cos(math.pi / sides)), places=9)

    def test_edge_polygon_square_matches_old_custom(self):
        """n = 4 with a given edge: h = R - a/2 (old square_custom)."""
        res = self.sp.polygon_for_edge(4, 25, 15)
        self.assertAlmostEqual(res['depth'], 5.0, places=9)
        self.assertAlmostEqual(res['across_flats'], 15.0, places=9)

    def test_edge_polygon_hexagon(self):
        # a = 10 mm on a 25 mm shaft: inradius = 10/(2 tan 30 deg) = 8.6603
        res = self.sp.polygon_for_edge(6, 25, 10)
        self.assertAlmostEqual(res['depth'], 12.5 - 5 * math.sqrt(3), places=9)
        self.assertAlmostEqual(res['across_flats'], 10 * math.sqrt(3), places=9)

    def test_edge_equal_to_max_edge_gives_zero_depth(self):
        for sides in (3, 4, 6, 8):
            a = self.sp.max_edge(sides, 20)
            res = self.sp.polygon_for_edge(sides, 20, a)
            self.assertAlmostEqual(res['depth'], 0.0, places=9)

    def test_edge_beyond_max_is_rejected(self):
        with self.assertRaises(ValueError):
            self.sp.polygon_for_edge(4, 25, 25 * 1.01)
        with self.assertRaises(ValueError):
            self.sp.polygon_for_edge(6, 25, 25 * math.tan(math.pi / 6) * 1.01)

    def test_validation(self):
        for sides in (2, 1, 0, -3):
            with self.assertRaises(ValueError):
                self.sp.max_polygon(sides, 25)
        with self.assertRaises(ValueError):
            self.sp.max_polygon(4.0, 25)          # must be an integer
        with self.assertRaises(ValueError):
            self.sp.max_polygon(True, 25)
        with self.assertRaises(ValueError):
            self.sp.max_polygon(4, 0)
        with self.assertRaises(ValueError):
            self.sp.max_polygon(4, -10)
        with self.assertRaises(ValueError):
            self.sp.polygon_for_edge(4, 25, 0)

    def test_max_profile_matches_edge_profile(self):
        """max_polygon(n, D) == polygon_for_edge(n, D, a_max)."""
        for sides in (3, 4, 6, 8, 12):
            mx = self.sp.max_polygon(sides, 25)
            ed = self.sp.polygon_for_edge(sides, 25, mx['edge_length'])
            self.assertAlmostEqual(mx['depth'], ed['depth'], places=9)

    def test_stock_for_edge_square(self):
        """n = 4: minimum stock diameter = a * sqrt(2), sharp corners."""
        res = self.sp.stock_for_edge(4, 15)
        self.assertAlmostEqual(res['diameter'], 15 * math.sqrt(2), places=9)
        self.assertAlmostEqual(res['across_flats'], 15.0, places=9)

    def test_stock_for_edge_general(self):
        for sides in (3, 5, 6, 8, 12):
            res = self.sp.stock_for_edge(sides, 10)
            self.assertAlmostEqual(res['diameter'], 10 / math.sin(math.pi / sides), places=9)
            self.assertAlmostEqual(res['across_flats'], 10 / math.tan(math.pi / sides), places=9)

    def test_stock_is_consistent_with_max_polygon(self):
        """The stock diameter yields exactly the requested edge as the max profile."""
        for sides in (3, 4, 6, 8, 12):
            stock = self.sp.stock_for_edge(sides, 12)
            got = self.sp.max_polygon(sides, stock['diameter'])
            self.assertAlmostEqual(got['edge_length'], 12, places=9)
            self.assertAlmostEqual(got['depth'], stock['circumradius'] - stock['inradius'], places=9)

    def test_stock_validation(self):
        with self.assertRaises(ValueError):
            self.sp.stock_for_edge(2, 10)
        with self.assertRaises(ValueError):
            self.sp.stock_for_edge(6, 0)


    def test_polygon_catalogue(self):
        self.assertEqual([p['id'] for p in POLYGONS],
                         ['triangle', 'square', 'hexagon', 'octagon', 'dodecagon'])
        self.assertEqual(polygon_by_id('hexagon')['sides'], 6)
        with self.assertRaises(ValueError):
            polygon_by_id('nonagon')


if __name__ == '__main__':
    unittest.main()

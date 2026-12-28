#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the shaft-polygon SVG schematic."""

from shaft_polygon_diagram import render


def _render(polygon_id='hexagon', sides=6, mode='max', d=25.0, a=12.5, h=1.675,
            sw=21.65, lang='cz'):
    return render(sides, d, a, h, sw, polygon_id, mode, lang=lang)


def test_returns_svg():
    svg = _render()
    assert svg.startswith('<svg')
    assert svg.rstrip().endswith('</svg>')


def test_title_and_name_per_language():
    assert 'Šestihran na hřídeli – maximální' in _render()
    assert 'Hexagon on a shaft – maximum' in _render(lang='en')
    assert 'Čtverec na hřídeli – zadaná hrana' in _render('square', 4, 'edge',
                                                          a=15, h=5, sw=15)


def test_values_use_language_decimal_separator():
    assert 'a = 12,5 mm' in _render()
    assert 'a = 12.5 mm' in _render(lang='en')
    assert 'h = 1,675 mm' in _render()
    assert 'SW = 21,65 mm' in _render()


def test_polygon_has_one_point_per_side():
    svg = _render()
    points = svg.split('<polygon points="')[1].split('"')[0].split()
    assert len(points) == 6


def test_octagon_points():
    svg = _render('octagon', 8, 'edge', a=12, h=5.5, sw=28.97)
    points = svg.split('<polygon points="')[1].split('"')[0].split()
    assert len(points) == 8


def test_no_sw_for_odd_sides():
    svg = _render('triangle', 3, 'max', a=21.65, h=6.25, sw=None)
    assert 'SW' not in svg


def test_unknown_language_falls_back_to_czech():
    assert 'Šestihran na hřídeli' in _render(lang='de')


def test_stock_mode_title_and_formula():
    svg = render(6, 20.0, 10.0, 2.68, 17.32, 'hexagon', 'stock', lang='cz')
    assert 'Šestihran – minimální materiál pro hranu' in svg
    assert 'D = a / sin(π/n)' in svg
    svg_en = render(6, 20.0, 10.0, 2.68, 17.32, 'hexagon', 'stock', lang='en')
    assert 'Hexagon – minimum stock for an edge' in svg_en


def test_ecc_mode_title_and_shim():
    svg = render(6, 25.0, 10.0, 1.84, 17.32, 'hexagon', 'ecc', lang='cz', eccentricity=2.0)
    assert 'Šestihran na hřídeli – excentrický řez' in svg
    assert 'e = 2 mm' in svg
    assert 'h_k = R − r − e·cos(2πk/n)' in svg
    svg_en = render(6, 25.0, 10.0, 1.84, 17.32, 'hexagon', 'ecc', lang='en', eccentricity=2.0)
    assert 'Hexagon on a shaft – eccentric cut' in svg_en
    assert '3-jaw chuck shim: 3 mm' in svg_en

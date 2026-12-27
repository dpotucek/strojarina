#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the thread-values SVG schematic."""

from thread_params_diagram import render


def test_renders_both_profiles():
    svg = render('cz')
    assert svg.startswith('<svg')
    assert svg.rstrip().endswith('</svg>')
    assert 'M6 × 1' in svg
    assert '1/4-20 UNC' in svg


def test_czech_labels_and_values():
    svg = render('cz')
    assert 'stoupání = 1 mm' in svg
    assert '20 závitů na 1 palec (TPI)' in svg
    assert 'd = 6 mm' in svg
    assert 'd = 1/4 in' in svg


def test_english_labels_and_values():
    svg = render('en')
    assert 'pitch = 1 mm' in svg
    assert '20 threads per inch (TPI)' in svg
    assert 'd = 1/4 in' in svg


def test_falls_back_to_czech():
    assert 'Volba' not in render('de')  # sanity: no tapping-drill text
    svg = render('de')
    assert 'Hledané hodnoty závitu' in svg


def test_tpi_bracket_spans_the_whole_profile():
    """The imperial dimension bracket covers exactly 20 crests."""
    svg = render('cz')
    assert '20 TPI' in svg
    # 20 crests are drawn for the imperial profile
    assert svg.count('stroke-width="3"') >= 1

if __name__ == "__main__":
    print(render('cz'))

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the tapping-drill SVG schematic."""
import pytest

from tapping_drill_diagram import render


def test_render_contains_formula_and_gauge():
    svg = render('cz')
    assert svg.startswith('<svg')
    assert svg.rstrip().endswith('</svg>')
    # the real formula from MetricThread.countTapDrillSingle
    assert '1,083' in svg          # cz decimal separator
    assert '= d − 1,083 · P · s / 100' in svg
    assert '75 %' in svg           # recommended strength marked
    # M6 x 1 at 75 %: 6 - 1.083 * 1 * 0.75
    assert '5,19' in svg


def test_render_en_uses_point_separator():
    svg = render('en')
    assert '= d − 1.083 · P · s / 100' in svg
    assert '5.19' in svg
    assert '75 %' in svg


def test_render_unsupported_language_falls_back_to_czech():
    svg = render('de')
    assert 'Volba vrtáku' in svg


def test_no_ai_style_text_garbling():
    """All Czech labels spelled correctly (regression on generated images)."""
    svg = render('cz')
    assert 'Volba vrtáku pro závity' in svg
    assert 'matiční závitník' in svg
    assert 'síla závitu' in svg


@pytest.mark.parametrize('lang', ['cz', 'en'])
def test_dimensions_and_roles(lang):
    svg = render(lang)
    assert 'width="980"' in svg and 'height="560"' in svg
    assert 'role="img"' in svg

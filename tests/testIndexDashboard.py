#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the dashboard grouping: calculations vs lookup/tables."""

from flask_app import app

CZ = ('/deleni', '/division-plate', '/differential', '/knurling', '/shaft-surfaces',
      '/material-bending', '/pulleys', '/sine-bar', '/triangles', '/redeni')
CZ_LOOKUP = ('/find-thread', '/tapping-drills', '/cutting-conditions', '/tapers', '/reamers', '/hardness')
EN = ('/en/dividing-head', '/en/division-plate', '/en/differential-thread', '/en/knurling',
      '/en/shaft-surfaces', '/en/material-bending', '/en/pulleys', '/en/sine-bar',
      '/en/triangles', '/en/solution-dilution')
EN_LOOKUP = ('/en/find-thread', '/en/tapping-drills', '/en/cutting-conditions',
             '/en/tapers', '/en/reamers', '/en/hardness')


def _index(path):
    return app.test_client().get(path).data.decode('utf-8')


def test_two_sections_with_titles():
    html = _index('/')
    assert 'class="section-title">Výpočty<' in html
    assert 'class="section-title lookup">Vyhledávání a tabulky<' in html
    html_en = _index('/en')
    assert 'class="section-title">Calculations<' in html_en
    assert 'class="section-title lookup">Lookup &amp; tables<' in html_en or \
        'class="section-title lookup">Lookup & tables<' in html_en


def test_all_cards_present_in_both_sections():
    for path, calc, lookup in (('/', CZ, CZ_LOOKUP), ('/en', EN, EN_LOOKUP)):
        html = _index(path)
        for url in calc + lookup:
            assert f"window.location.href='{url}'" in html, (path, url)


def test_cards_ordered_by_section():
    html = _index('/')
    calc_pos = [html.index(f"href='{u}'") for u in CZ]
    lookup_pos = [html.index(f"href='{u}'") for u in CZ_LOOKUP]
    assert calc_pos == sorted(calc_pos)
    assert lookup_pos == sorted(lookup_pos)
    assert max(calc_pos) < min(lookup_pos)          # lookup section comes after


def test_lookup_cards_are_marked():
    html = _index('/')
    for url in CZ_LOOKUP:
        assert f'class="tool-card lookup" onclick="window.location.href=\'{url}\'' in html
    for url in CZ:
        assert f'class="tool-card" onclick="window.location.href=\'{url}\'' in html

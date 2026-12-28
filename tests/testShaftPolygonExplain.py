#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the explanatory schematics of the eccentric cut and the shim."""

from shaft_polygon_explain import render_eccentric, render_shim
from flask_app import app


def test_eccentric_picture():
    svg = render_eccentric('cz')
    assert svg.startswith('<svg') and svg.rstrip().endswith('</svg>')
    assert 'Co je excentricita e' in svg
    assert 'h_k = R − r − e·cos(2πk/n)' in svg
    assert 'What the eccentricity e means' in render_eccentric('en')


def test_shim_picture():
    svg = render_shim('cz')
    assert svg.startswith('<svg') and svg.rstrip().endswith('</svg>')
    assert 'podložka s = 1,5·e' in svg
    assert 'tři čelisti po 120° · e = 2s/3' in svg
    assert 'shim s = 1.5·e' in render_shim('en')


def test_pages_embed_both_pictures():
    client = app.test_client()
    for page, titles in (('/shaft-surfaces', ('Co je excentricita e', 'Excentricita v tříčelisťovém sklíčidle')),
                         ('/en/shaft-surfaces', ('What the eccentricity e means',
                                                 'Eccentricity in a three-jaw chuck'))):
        html = client.get(page).data.decode('utf-8')
        for title in titles:
            assert title in html, (page, title)

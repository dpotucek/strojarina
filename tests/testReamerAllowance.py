#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the reamer allowance module and page."""

import pytest

from reamer_allowance import (allowance_range, calculate, hole_tolerance,
                              reamer_table)
from flask_app import app


class TestReamerModule:
    def test_hole_tolerance_iso_286(self):
        # ISO 286-2 upper deviations for H-holes
        assert hole_tolerance(3, 'H7') == 0.010
        assert hole_tolerance(10, 'H7') == 0.015
        assert hole_tolerance(25, 'H7') == 0.021
        assert hole_tolerance(50, 'H7') == 0.025
        assert hole_tolerance(10, 'H6') == 0.009
        assert hole_tolerance(10, 'H8') == 0.022
        assert hole_tolerance(10, 'H9') == 0.036
        assert hole_tolerance(0.5, 'H7') == 0.010      # the 0-3 mm band

    def test_hole_tolerance_validation(self):
        with pytest.raises(ValueError):
            hole_tolerance(10, 'H5')
        with pytest.raises(ValueError):
            hole_tolerance(0, 'H7')
        with pytest.raises(ValueError):
            hole_tolerance(600, 'H7')

    def test_allowance_ranges_cover_all_sizes(self):
        assert allowance_range(2) == (0.08, 0.12)
        assert allowance_range(10) == (0.15, 0.25)
        assert allowance_range(100) == (0.40, 0.50)
        assert allowance_range(150) == (0.40, 0.60)

    def test_calculate(self):
        res = calculate(10, 'H7')
        assert res['tolerance'] == 0.015
        assert res['upper_limit'] == 10.015
        assert res['midpoint'] == 10.0075
        assert res['allowance'] == 0.20
        assert res['pre_drill'] == 9.80
        assert res['pre_drill_min'] == 9.75
        assert res['pre_drill_max'] == 9.85
        assert res['increase'] == pytest.approx(0.2075)

    def test_table_rows(self):
        rows = reamer_table()
        assert len(rows) == 20
        assert rows[0]['size'] == 1.0 and rows[-1]['size'] == 100.0
        row10 = next(r for r in rows if r['size'] == 10.0)
        assert row10['h7'] == 0.015
        assert row10['pre_drill'] == 9.80


class TestReamerWeb:
    def test_pages(self):
        client = app.test_client()
        for page in ('/reamers', '/en/reamers'):
            r = client.get(page)
            assert r.status_code == 200
            html = r.data.decode('utf-8')
            assert 'H7' in html and '9.80' in html

    def test_api_calculate(self):
        client = app.test_client()
        r = client.post('/api/reamers/calculate', json={'diameter': 10, 'grade': 'H7'})
        d = r.get_json()
        assert d['success']
        assert d['tolerance'] == 0.015
        assert d['pre_drill'] == 9.8
        assert d['increase'] == pytest.approx(0.2075, abs=1e-4)

    def test_api_default_grade(self):
        client = app.test_client()
        d = client.post('/api/reamers/calculate', json={'diameter': 25}).get_json()
        assert d['grade'] == 'H7'
        assert d['tolerance'] == 0.021

    def test_api_bad_input_400(self):
        client = app.test_client()
        assert client.post('/api/reamers/calculate', json={'diameter': -1}).status_code == 400
        assert client.post('/api/reamers/calculate',
                           json={'diameter': 10, 'grade': 'H5'}).status_code == 400

    def test_dashboard_links(self):
        client = app.test_client()
        assert "window.location.href='/reamers'" in client.get('/').data.decode('utf-8')
        assert "window.location.href='/en/reamers'" in client.get('/en').data.decode('utf-8')

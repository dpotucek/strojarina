#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Web/API tests for the shaft polygon calculator and its page."""

import math

from flask_app import app


class TestShaftPolygonWeb:

    def setup_method(self):
        self.client = app.test_client()

    def _post(self, payload):
        return self.client.post('/api/shaft-polygon', json=payload)

    def test_hexagon_max(self):
        data = self._post({'polygon': 'hexagon', 'mode': 'max', 'diameter': 25}).get_json()
        assert data['success']
        assert data['sides'] == 6
        assert data['edge_length'] == 12.5
        assert abs(data['depth'] - 12.5 * (1 - math.cos(math.pi / 6))) < 1e-3
        assert abs(data['across_flats'] - 25 * math.cos(math.pi / 6)) < 1e-3
        assert data['diagram'].startswith('<svg')

    def test_square_matches_legacy_api(self):
        old = self.client.post('/api/shaft-surfaces',
                               json={'type': 'square', 'diameter': 25}).get_json()
        new = self._post({'polygon': 'square', 'mode': 'max', 'diameter': 25}).get_json()
        assert abs(old['edge_length'] - new['edge_length']) < 0.01
        assert abs(old['depth'] - new['depth']) < 0.01

    def test_hexagon_given_edge(self):
        data = self._post({'polygon': 'hexagon', 'mode': 'edge',
                           'diameter': 25, 'edge_length': 10}).get_json()
        assert data['success']
        assert abs(data['depth'] - (12.5 - 5 * math.sqrt(3))) < 1e-3
        assert abs(data['across_flats'] - 10 * math.sqrt(3)) < 1e-3

    def test_sides_without_polygon_id(self):
        data = self._post({'sides': 8, 'mode': 'max', 'diameter': 20}).get_json()
        assert data['success'] and data['sides'] == 8
        assert abs(data['edge_length'] - 20 * math.sin(math.pi / 8)) < 1e-3

    def test_stock_for_edge(self):
        data = self._post({'polygon': 'hexagon', 'mode': 'stock', 'edge_length': 10}).get_json()
        assert data['success']
        assert abs(data['diameter'] - 20.0) < 1e-3          # 10 / sin(30 deg)
        assert abs(data['across_flats'] - 10 * math.sqrt(3)) < 1e-3
        assert data['diagram'].startswith('<svg')

    def test_stock_does_not_need_diameter(self):
        r = self._post({'polygon': 'square', 'mode': 'stock', 'edge_length': 15})
        assert r.status_code == 200
        assert abs(r.get_json()['diameter'] - 15 * math.sqrt(2)) < 1e-3

    def test_stock_requires_edge(self):
        r = self._post({'polygon': 'square', 'mode': 'stock'})
        assert r.status_code == 400


    def test_eccentric(self):
        data = self._post({'polygon': 'hexagon', 'mode': 'ecc', 'diameter': 25,
                           'edge_length': 10, 'eccentricity': 2}).get_json()
        assert data['success']
        assert data['sides'] == 6
        assert data['eccentricity'] == 2.0
        assert data['eccentricity_max'] == 2.5
        assert data['depths'] == [1.84, 2.84, 4.84, 5.84, 4.84, 2.84]
        assert abs(data['shim'] - 3.0) < 1e-3
        assert data['diagram'].startswith('<svg')

    def test_eccentric_too_large_is_400(self):
        r = self._post({'polygon': 'hexagon', 'mode': 'ecc', 'diameter': 25,
                        'edge_length': 10, 'eccentricity': 5})
        assert r.status_code == 400
        assert 'Excentricita' in r.get_json()['error']

    def test_eccentric_zero_equals_centre(self):
        e0 = self._post({'polygon': 'square', 'mode': 'ecc', 'diameter': 25,
                         'edge_length': 15, 'eccentricity': 0}).get_json()
        centred = self._post({'polygon': 'square', 'mode': 'edge', 'diameter': 25,
                              'edge_length': 15}).get_json()
        assert abs(e0['depth'] if 'depth' in e0 else e0['depth_max'] - centred['depth']) < 1e-3


    def test_odd_polygon_has_no_across_flats(self):
        data = self._post({'polygon': 'triangle', 'mode': 'max', 'diameter': 20}).get_json()
        assert data['across_flats'] is None

    def test_edge_too_long_is_400(self):
        response = self._post({'polygon': 'square', 'mode': 'edge',
                               'diameter': 25, 'edge_length': 30})
        assert response.status_code == 400
        assert response.get_json()['success'] is False

    def test_unknown_polygon_is_400(self):
        response = self._post({'polygon': 'nonagon', 'mode': 'max', 'diameter': 25})
        assert response.status_code == 400

    def test_bad_mode_is_400(self):
        response = self._post({'polygon': 'hexagon', 'mode': 'foo', 'diameter': 25})
        assert response.status_code == 400

    def test_page_renders_polygon_tabs_both_languages(self):
        for page in ('/shaft-surfaces', '/en/shaft-surfaces'):
            html = self.client.get(page).data.decode('utf-8')
            for pid in ('square', 'hexagon', 'octagon', 'dodecagon', 'triangle'):
                assert f'data-polygon="{pid}"' in html
            assert '/api/shaft-polygon' in html

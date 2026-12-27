#!/usr/bin/env python3
"""Web tests: material-bending page has the schematic, API returns it."""

import unittest

from flask_app import app


class TestMaterialBendingWeb(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_pages_contain_diagram(self):
        for page, marker in (('/material-bending', 'neutr\u00e1ln\u00ed osa'),
                             ('/en/material-bending', 'neutral axis')):
            with self.subTest(page=page):
                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                body = response.data.decode()
                self.assertIn('<svg', body)
                self.assertIn(marker, body)
                self.assertIn('bending-diagram', body)

    def test_api_returns_diagram_and_lengths(self):
        response = self.client.post('/api/material-bending',
                                    json={'thickness': 3, 'radius': 76,
                                          'angle': 90, 'lang': 'cz'})
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertIn('<svg', data['diagram'])
        self.assertIn('R = 76', data['diagram'])
        self.assertIn('t = 3', data['diagram'])
        self.assertAlmostEqual(data['material_length'], 121.74, places=1)
        self.assertAlmostEqual(data['outer_length'], 124.09, places=1)
        self.assertAlmostEqual(data['inner_length'], 119.38, places=1)

    def test_api_diagram_follows_input(self):
        data = self.client.post('/api/material-bending',
                                json={'thickness': 2, 'radius': 50,
                                      'angle': 45, 'lang': 'en'}).get_json()
        self.assertIn('R = 50', data['diagram'])
        self.assertIn('t = 2', data['diagram'])
        self.assertIn('\u03b2 = 45\u00b0', data['diagram'])
        self.assertIn('neutral axis', data['diagram'])

if __name__ == '__main__':
    unittest.main()

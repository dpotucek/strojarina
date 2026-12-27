#!/usr/bin/env python3
"""Web tests: three-pulley (compound drive) tab and API."""

import unittest

from flask_app import app


class TestPulleysCompoundWeb(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_pages_have_third_tab_and_diagram(self):
        for page, tab_label, shaft in (('/pulleys', 'T\u0159i \u0159emenice', 'spole\u010dn\u00e1 h\u0159\u00eddel'),
                                       ('/en/pulleys', 'Three Pulleys', 'common shaft')):
            with self.subTest(page=page):
                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                body = response.data.decode()
                self.assertIn(tab_label, body)
                self.assertIn('diagram-compound', body)
                self.assertIn(shaft, body)
                self.assertEqual(body.count('<svg'), 3)   # drive + find + compound

    def test_api_compound(self):
        response = self.client.post('/api/pulleys',
                                    json={'type': 'compound', 'driver_rpm': 1450,
                                          'd1': 10, 'd2': 20, 'd3': 8, 'd4': 16,
                                          'c1': 65, 'c2': 45})
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['type'], 'compound')
        self.assertAlmostEqual(data['n2'], 725.0, places=2)
        self.assertAlmostEqual(data['n4'], 362.5, places=2)
        self.assertAlmostEqual(data['ratio'], 4.0, places=3)
        self.assertAlmostEqual(data['belt_length1'], 177.51, places=1)
        self.assertAlmostEqual(data['belt_length2'], 128.05, places=1)

    def test_api_compound_rejects_zero(self):
        response = self.client.post('/api/pulleys',
                                    json={'type': 'compound', 'driver_rpm': 1450,
                                          'd1': 10, 'd2': 0, 'd3': 8, 'd4': 16,
                                          'c1': 65, 'c2': 45})
        data = response.get_json()
        self.assertFalse(data['success'])


if __name__ == '__main__':
    unittest.main()

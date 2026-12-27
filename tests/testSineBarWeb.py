#!/usr/bin/env python3
"""Web tests: sine-bar page has the schematic, API returns it."""

import unittest

from flask_app import app


class TestSineBarWeb(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_pages_contain_diagram(self):
        for page, marker in (('/sine-bar', '\u00fahel naklon\u011bn\u00ed'),
                             ('/en/sine-bar', 'tilt angle')):
            with self.subTest(page=page):
                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                body = response.data.decode()
                self.assertIn('<svg', body)
                self.assertIn(marker, body)
                self.assertIn('sine-bar-diagram', body)

    def test_api_link_returns_diagram(self):
        data = self.client.post('/api/sine-bar',
                                json={'method': 'link', 'angle': 15,
                                      'big_cylinder': 20, 'center_distance': 40,
                                      'lang': 'cz'}).get_json()
        self.assertTrue(data['success'])
        self.assertIn('<svg', data['diagram'])
        self.assertIn('d\u2081 = 20', data['diagram'])
        self.assertIn('d\u2082 = ', data['diagram'])
        # link variant: its badge and the drawn strap, no touch marker
        self.assertIn('metoda spojek', data['diagram'])
        self.assertIn('fill="#e2e8f0"', data['diagram'])
        self.assertNotIn('r="7"', data['diagram'])
        # minimum centre distance L such that the rollers just touch
        self.assertAlmostEqual(data['min_center_distance'], 23.0024, places=3)

    def test_api_link_rejects_overlapping_rollers(self):
        response = self.client.post('/api/sine-bar',
                                    json={'method': 'link', 'angle': 15,
                                          'big_cylinder': 20, 'center_distance': 3})
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('overlap', data['error'])

    def test_api_contact_returns_diagram(self):
        data = self.client.post('/api/sine-bar',
                                json={'method': 'contact', 'angle': 15,
                                      'big_cylinder': 20, 'lang': 'en'}).get_json()
        self.assertTrue(data['success'])
        self.assertIn('<svg', data['diagram'])
        self.assertIn('tilt angle', data['diagram'])
        self.assertAlmostEqual(data["small_cylinder"], 15.3818, places=3)
        # contact variant: its badge and the touch marker, no strap
        self.assertIn('contact method', data['diagram'])
        self.assertIn('r="7"', data['diagram'])
        self.assertNotIn('fill="#e2e8f0"', data['diagram'])

    def test_api_contact_returns_diagram_cz(self):
        data = self.client.post('/api/sine-bar',
                                json={'method': 'contact', 'angle': 15,
                                      'big_cylinder': 20, 'lang': 'cz'}).get_json()
        self.assertTrue(data['success'])
        self.assertIn('metoda dot\u00fdkaj\u00edc\u00edch se v\u00e1le\u010dk\u016f', data['diagram'])


    def test_api_link_minimum_check_uses_entered_d2_consistency(self):
        # L slightly above the boundary d1 / (1 - sin(a/2)) is accepted
        data = self.client.post('/api/sine-bar',
                                json={'method': 'link', 'angle': 15,
                                      'big_cylinder': 20, 'center_distance': 23.01}).get_json()
        self.assertTrue(data['success'])
        self.assertAlmostEqual(data['min_center_distance'], 23.0024, places=3)

    def test_api_link_rejects_just_below_boundary(self):
        data = self.client.post('/api/sine-bar',
                                json={'method': 'link', 'angle': 15,
                                      'big_cylinder': 20, 'center_distance': 22.99}).get_json()
        self.assertFalse(data['success'])
        self.assertIn('too small', data['error'])


if __name__ == '__main__':
    unittest.main()

import unittest

from flask_app import app

class TestDivisionPlateWeb(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_division_plate_pages_display_diagram(self):
        for page in ("/division-plate", "/en/division-plate"):
            with self.subTest(page=page):
                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.data.count(b"<svg"), 1)
                self.assertNotIn(b"deleniKotoucky.png", response.data)

    def test_division_plate_returns_dynamic_diagram(self):
        response = self.client.post('/api/division-plate',
                                    json={'divisions': 14, 'diameter': 112, 'lang': 'cz'})
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertIn('<svg', data['diagram'])
        # r = 16.03 mm, 2r = 32.06 mm, R + r = 72.03 mm (cz comma)
        self.assertIn('16,03', data['diagram'])
        self.assertIn('32,06', data['diagram'])

    def test_division_plate_diagram_has_n_discs(self):
        import re
        data = self.client.post('/api/division-plate',
                                json={'divisions': 8, 'diameter': 236, 'lang': 'en'}).get_json()
        self.assertIn('N = 8', data['diagram'])
        # one orange circle per small disc, none for the main disc (blue)
        self.assertEqual(data['diagram'].count('fill="#fbd38d"'), 8)
        self.assertEqual(data['diagram'].count('fill="#dbe8fb"'), 1)
        self.assertTrue(re.search(r'r = \d+\.\d+ mm', data['diagram']))
        # the computed radius 73.15 mm is what the diagram shows
        self.assertIn('73.15', data['diagram'])

if __name__ == "__main__":
    unittest.main()

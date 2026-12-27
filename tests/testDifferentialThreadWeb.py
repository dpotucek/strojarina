import unittest

from flask_app import app

class TestDifferentialThreadWeb(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_differential_pages_display_diagram(self):
        for page in ("/differential", "/en/differential-thread"):
            with self.subTest(page=page):
                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.data.count(b"<svg"), 1)
                self.assertNotIn(b"DifferentialThread.png", response.data)

    def test_differential_returns_dynamic_diagram(self):
        response = self.client.post('/api/differential',
                                    json={'pozadovane_stoupani': 1.8, 'jednotky': 'mm',
                                          'lang': 'cz'})
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertIn('<svg', data['diagram'])
        # p1 = 0,6, p2 = 0,45, effective 1,8 mm (cz decimal comma)
        self.assertIn('p₁ = 0,6 mm', data['diagram'])
        self.assertIn('p₂ = 0,45 mm', data['diagram'])
        self.assertIn('1,8', data['diagram'])

    def test_differential_diagram_tpi_and_language(self):
        # TPI: change 1.25 in/rev -> 0.8 in/rev = 1/0.8 TPI ... use a real pair
        data = self.client.post('/api/differential',
                                json={'pozadovane_stoupani': 60, 'jednotky': 'tpi',
                                      'lang': 'en'}).get_json()
        self.assertTrue(data['success'])
        self.assertIn('TPI', data['diagram'])
        self.assertIn('in/turn', data['diagram'])

    def test_directly_available_pitch_returns_thread_list(self):
        """Directly available pitch -> error plus the catalogue threads with that pitch."""
        response = self.client.post('/api/differential', json={'pozadovane_stoupani': 20, 'jednotky': 'in'})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('přímo dostupné', data['error'])
        names = [t['name'] for t in data['threads']]
        self.assertIn('1/4 UNC', names)
        self.assertIn('3/4 UNEF', names)
        self.assertTrue(all(t['pitch_tpi'] == 20 for t in data['threads']))
        # sorted by major diameter
        diams = [t['diameter_mm'] for t in data['threads']]
        self.assertEqual(diams, sorted(diams))

    def test_directly_available_pitch_mm_returns_thread_list(self):
        response = self.client.post('/api/differential', json={'pozadovane_stoupani': 0.5, 'jednotky': 'mm'})
        data = response.get_json()
        self.assertFalse(data['success'])
        names = [t['name'] for t in data['threads']]
        self.assertIn('M3 Coarse', names)
        self.assertIn('M5 Fine', names)
        self.assertTrue(all(t['pitch_mm'] == 0.5 for t in data['threads']))
        # payload carries the requested pitch so the page heading can be rendered
        self.assertEqual(data['pozadovane_stoupani'], 0.5)
        self.assertEqual(data['jednotky'], 'mm')

    def test_pitch_not_available_still_calculates(self):
        response = self.client.post('/api/differential', json={'pozadovane_stoupani': 1.8, 'jednotky': 'mm'})
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertNotIn('threads', data)

    def test_successful_calculation_lists_threads_for_both_pitches(self):
        """Success response carries catalogue threads realizing both pitches."""
        response = self.client.post('/api/differential',
                                    json={'pozadovane_stoupani': 1.8, 'jednotky': 'mm'})
        data = response.get_json()
        self.assertTrue(data['success'])
        # the pair itself: 0.6 mm coarse, 0.45 mm fine
        self.assertEqual(data['hruby_zavit'], 0.6)
        self.assertEqual(data['jemny_zavit'], 0.45)
        # every listed coarse thread really has the coarse pitch (ThreadPool search)
        self.assertTrue(all(t['pitch_mm'] == 0.6 for t in data['hruby_zavity']))
        self.assertTrue(all(t['pitch_mm'] == 0.45 for t in data['jemny_zavity']))
        names_coarse = [t['name'] for t in data['hruby_zavity']]
        names_fine = [t['name'] for t in data['jemny_zavity']]
        self.assertIn('M3.5 Coarse', names_coarse)
        self.assertIn('M2.5 Coarse', names_fine)

    def test_thread_lists_tpi(self):
        data = self.client.post('/api/differential',
                                json={'pozadovane_stoupani': 60, 'jednotky': 'tpi'}).get_json()
        self.assertTrue(data['success'])
        self.assertTrue(data['hruby_zavity'])
        self.assertTrue(all(t['pitch_tpi'] == 40 for t in data['hruby_zavity']))

    def test_templates_render_thread_lists_labels(self):
        """Templates ship the JS branch rendering both thread lists."""
        for template, needle in (('differential.html', b'hruby_zavity'),
                                 ('differential_en.html', b'the coarse pitch')):
            with open(f'src/templates/{template}', 'rb') as fh:
                self.assertIn(needle, fh.read())

if __name__ == "__main__":
    unittest.main()

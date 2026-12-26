import unittest

from flask_app import app

class TestDifferentialThreadWeb(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_differential_pages_display_image(self):
        for page in ("/differential", "/en/differential-thread"):
            with self.subTest(page=page):
                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                self.assertIn(b"/static/data/DifferentialThread.png", response.data)

    def test_differential_thread_image_is_available(self):
        response = self.client.get("/static/data/DifferentialThread.png")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "image/png")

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

if __name__ == "__main__":
    unittest.main()

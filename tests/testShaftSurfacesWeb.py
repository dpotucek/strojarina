import unittest

from flask_app import app

IMAGES_CZ = ("shaft_ploska.png", "shaft_ctverec_max.png", "shaft_ctverec_hrana.png")
IMAGES_EN = ("shaft_ploska_en.png", "shaft_ctverec_max_en.png", "shaft_ctverec_hrana_en.png")


class TestShaftSurfacesWeb(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_pages_display_language_images(self):
        for page, images in (("/shaft-surfaces", IMAGES_CZ),
                             ("/en/shaft-surfaces", IMAGES_EN)):
            with self.subTest(page=page):
                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                for image in images:
                    self.assertIn(("/static/data/" + image).encode(), response.data)

    def test_images_are_available(self):
        for image in IMAGES_CZ + IMAGES_EN:
            with self.subTest(image=image):
                response = self.client.get("/static/data/" + image)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.mimetype, "image/png")

    def test_flat_depth(self):
        response = self.client.post("/api/shaft-surfaces",
                                    json={"type": "flat", "diameter": 25, "width": 7})
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertAlmostEqual(data["depth"], 0.5, places=3)

    def test_square_max(self):
        response = self.client.post("/api/shaft-surfaces",
                                    json={"type": "square", "diameter": 25})
        data = response.get_json()
        self.assertAlmostEqual(data["depth"], 3.66, places=2)
        self.assertAlmostEqual(data["edge_length"], 17.68, places=2)

    def test_square_custom(self):
        response = self.client.post("/api/shaft-surfaces",
                                    json={"type": "square_custom", "diameter": 25, "edge_length": 15})
        data = response.get_json()
        self.assertAlmostEqual(data["depth"], 5.0, places=3)


if __name__ == "__main__":
    unittest.main()

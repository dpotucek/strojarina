#!/usr/bin/env python3
"""Web tests: triangle pages show a diagram and the API returns one."""

import unittest

from flask_app import app


class TestTrianglesWeb(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_pages_have_symbol_sketches(self):
        for page, marker in (("/triangles", "zadan\u00e1 hodnota"),
                             ("/en/triangles", "entered value")):
            with self.subTest(page=page):
                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                body = response.data.decode()
                self.assertEqual(body.count("<svg"), 3)     # right + general + isosceles sketches
                self.assertIn("\u03b1", body)
                self.assertIn("\u03b3", body)

    def test_old_png_images_are_gone(self):
        for page in ("/triangles", "/en/triangles"):
            body = self.client.get(page).data.decode()
            self.assertNotIn("PravouhlyTrjuhelnik.png", body)
            self.assertNotIn("ObecnyTrjuhelnik.png", body)

    def test_right_triangle_returns_diagram(self):
        response = self.client.post("/api/triangles/right",
                                    json={"a": 12, "b": 9, "lang": "cz"})
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertIn("<svg", data["diagram"])
        self.assertIn("A = 12", data["diagram"])
        self.assertIn("C = 15", data["diagram"])
        self.assertEqual(sorted(data["given"]), ["a", "b"])

    def test_common_triangle_returns_diagram(self):
        response = self.client.post("/api/triangles/common",
                                    json={"a": 5, "b": 6, "c": 7, "lang": "en"})
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertIn("A = 5", data["diagram"])
        self.assertIn("entered value", data["diagram"])

    def test_language_switch(self):
        cz = self.client.post("/api/triangles/right",
                              json={"a": 3, "b": 4, "lang": "cz"}).get_json()
        en = self.client.post("/api/triangles/right",
                              json={"a": 3, "b": 4}).get_json()
        self.assertIn("zadan\u00e1 hodnota", cz["diagram"])
        self.assertIn("zadan\u00e1 hodnota", en["diagram"])   # default is cz

    def test_angle_zero_hundred_ten_degrees(self):
        data = self.client.post("/api/triangles/common",
                                json={"a": 9, "angle_B": 35, "angle_C": 110,
                                      "lang": "cz"}).get_json()
        self.assertIn("\u03b3 = 110\u00b0", data["diagram"])

    def test_isosceles_page_has_sketch(self):
        for page, marker in (("/triangles", "rovnoramenn\u00fd"),
                             ("/en/triangles", "Isosceles")):
            body = self.client.get(page).data.decode()
            self.assertEqual(body.count("<svg"), 3)     # right + general + isosceles
            self.assertIn(marker, body)

    def test_isosceles_api_returns_diagram(self):
        response = self.client.post("/api/triangles/isosceles",
                                    json={"a": 5, "c": 6, "lang": "cz"})
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertIn("<svg", data["diagram"])
        self.assertIn("A = 5", data["diagram"])
        self.assertIn("C = 6", data["diagram"])
        self.assertEqual(data["height_to_base"], 4.0)
        self.assertEqual(sorted(data["given"]), ["a", "c"])

    def test_isosceles_api_rejects_unequal_legs(self):
        response = self.client.post("/api/triangles/isosceles",
                                    json={"a": 5, "b": 6, "c": 6})
        data = response.get_json()
        self.assertFalse(data["success"])
        self.assertIn("equal legs", data["error"])


if __name__ == "__main__":
    unittest.main()

import unittest
from io import BytesIO
from PIL import Image
from routing import GR, OD, DESTS, directions
from server import create_app


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app(
            lambda image: {"node": "A", "orientation": "n", "confidence": 0.9}
        ).test_client()

    def test_restroom(self):
        photo = BytesIO()
        Image.new("RGB", (32, 32)).save(photo, "JPEG")
        photo.seek(0)
        result = self.client.post(
            "/api/navigate", data={"destination": "GG", "photo": (photo, "test.jpg")}
        )
        self.assertEqual(result.status_code, 200)
        route = result.json["directions"]
        self.assertEqual(route["destination"], "Basement Women's Restroom")
        self.assertIn("women's restroom", route["steps"][-1]["instruction"])

    def test_invalid_photo(self):
        result = self.client.post(
            "/api/navigate",
            data={"destination": "GG", "photo": (BytesIO(b"bad"), "test.jpg")},
        )
        self.assertEqual(result.status_code, 400)
        self.assertNotIn("directions", result.json)

    def test_routes(self):
        for node in GR:
            for orientation in OD:
                for dest, name in DESTS.items():
                    result = directions(node, orientation, dest)
                    self.assertEqual(result["destination"], name)
                    self.assertEqual(result["arrived"], node == dest)
                    self.assertEqual(bool(result["steps"]), node != dest)

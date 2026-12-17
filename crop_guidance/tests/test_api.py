import unittest

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


class ApiTest(unittest.TestCase):
    def test_health(self):
        response = client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_post(self):
        response = client.post("/crop-advice", json={"gwl": -18, "month": "Dec"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["season"]["name"], "Rabi")

    def test_get(self):
        self.assertEqual(client.get("/crop-advice?gwl=7&month=7").status_code, 200)

    def test_post_numeric_strings(self):
        response = client.post("/crop-advice", json={"gwl": "18", "month": "12"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["input"], {"gwl_m_below_ground": 18, "month": 12})

    def test_invalid_input(self):
        response = client.post("/crop-advice", json={"gwl": 900, "month": 13})
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["status"], "INVALID_INPUT")
        self.assertEqual(len(response.json()["errors"]), 2)

    def test_rules(self):
        response = client.get("/crop-advice/rules")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["crops"])
        self.assertIsNone(response.json()["depth_bands"][-1]["max_m"])

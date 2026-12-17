import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import app
from crop_guidance.api import install_error_handlers, router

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

    def test_non_object_body(self):
        for response in (
            client.post("/crop-advice", json=[18, 12]),
            client.post("/crop-advice", content="{", headers={"content-type": "application/json"}),
        ):
            self.assertEqual(response.status_code, 422)
            self.assertEqual(response.json()["status"], "INVALID_INPUT")
            self.assertTrue(all(isinstance(e, str) for e in response.json()["errors"]))

    def test_host_app_keeps_its_own_errors(self):
        host = FastAPI()
        host.include_router(router, prefix="/api")
        install_error_handlers(host)

        @host.get("/other")
        def other(n: int):
            return n

        host_client = TestClient(host)
        self.assertEqual(host_client.post("/api/crop-advice", json=[]).json()["status"], "INVALID_INPUT")
        self.assertIn("detail", host_client.get("/other?n=x").json())

    def test_rules(self):
        response = client.get("/crop-advice/rules")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["crops"])
        self.assertIsNone(response.json()["depth_bands"][-1]["max_m"])

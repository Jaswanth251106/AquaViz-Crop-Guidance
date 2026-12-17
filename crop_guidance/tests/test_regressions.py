"""Regression tests for the v1.0.0 audit findings (AUDIT_REPORT.md)."""

import unittest
from decimal import Decimal

from app import app
from crop_guidance.api import MAX_BODY_BYTES, router
from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient

from crop_guidance import InputError, recommend_crops, rules

client = TestClient(app)
JSON = {"content-type": "application/json"}

# (season, crop, water need, FAO range): a change here must be deliberate and reviewed.
CROP_TABLE = [
    "Kharif|Rice|High|450-700",
    "Kharif|Sugarcane|High|1500-2500",
    "Kharif|Cotton|High|700-1300",
    "Kharif|Maize|Medium|500-800",
    "Kharif|Soybean|Medium|450-700",
    "Kharif|Groundnut|Medium|500-700",
    "Kharif|Jowar|Low|450-650",
    "Kharif|Bajra|Low|450-650",
    "Kharif|Ragi|Low|",
    "Kharif|Moong|Low|300-500",
    "Kharif|Urad|Low|300-500",
    "Kharif|Tur|Low|",
    "Rabi|Potato|High|500-700",
    "Rabi|Onion|High|350-550",
    "Rabi|Wheat|Medium|450-650",
    "Rabi|Sunflower|Medium|600-1000",
    "Rabi|Chickpea|Low|",
    "Rabi|Mustard|Low|",
    "Rabi|Lentil|Low|",
    "Rabi|Barley|Low|450-650",
    "Rabi|Pea|Low|350-500",
    "Zaid|Summer paddy|High|450-700",
    "Zaid|Watermelon|Medium|400-600",
    "Zaid|Muskmelon|Medium|400-600",
    "Zaid|Cucumber|Medium|",
    "Zaid|Tomato|Medium|400-800",
    "Zaid|Moong|Low|300-500",
    "Zaid|Fodder sorghum|Low|450-650",
]

DRIP = "Water is deep: use drip"
EARLY = "Irrigate early"
BOREWELL = "Avoid drilling"


def reason(gwl, month, crop):
    result = recommend_crops(gwl, month)
    items = result["recommended_crops"] + result["not_recommended_crops"]
    return next(item["reason"] for item in items if item["crop"] == crop)


def advised(gwl, month, start):
    return any(text.startswith(start) for text in recommend_crops(gwl, month)["advisories"])


class RuleTest(unittest.TestCase):
    def test_season_of_each_month(self):
        expected = ["Rabi"] * 2 + ["Zaid"] * 3 + ["Kharif"] * 5 + ["Rabi"] * 2
        self.assertEqual([recommend_crops(8, m)["season"]["name"] for m in range(1, 13)], expected)

    def test_crop_table(self):
        actual = [
            "|".join((c["season"], c["crop"], c["water_need"], "-".join(map(str, c["fao_range_mm"] or ()))))
            for c in rules.CROPS
        ]
        self.assertEqual(actual, CROP_TABLE)

    def test_max_depth_boundary(self):
        self.assertEqual(recommend_crops(200, 1)["status"], "OK")
        with self.assertRaises(InputError):
            recommend_crops(200.01, 1)

    def test_advisory_thresholds(self):
        for start, inside, outside in (
            (DRIP, (25, 12), (15, 12)),
            (BOREWELL, (25, 12), (15, 12)),
            (EARLY, (8, 4), (3, 4)),
        ):
            self.assertTrue(advised(*inside, start), start)
            self.assertFalse(advised(*outside, start), start)

    def test_sowing_hints(self):
        for month, hint in ((10, "Rabi sowing begins."), (2, "Zaid sowing begins."), (5, "Kharif sowing begins.")):
            self.assertIn(hint, recommend_crops(8, month)["advisories"])
        self.assertFalse([a for a in recommend_crops(8, 12)["advisories"] if "sowing" in a])

    def test_summer_paddy_is_always_not_advised(self):
        # Intentional: kept in the list as an explicit warning.
        for depth in (0, 3, 5, 10, 20, 40, 200):
            for month in (3, 4, 5):
                result = recommend_crops(depth, month)
                self.assertNotIn("Summer paddy", [c["crop"] for c in result["recommended_crops"]])
                self.assertIn("Summer paddy", [c["crop"] for c in result["not_recommended_crops"]])


class WordingTest(unittest.TestCase):
    def test_reasons(self):
        self.assertEqual(
            reason(18, 12, "Wheat"),
            "Wheat has a medium water need and is suggested only with careful irrigation. "
            "Needs several irrigations at key growth stages. Groundwater is 18 m below ground (Limited band).",
        )
        self.assertIn("is suggested for this water level and season", reason(8, 12, "Wheat"))
        self.assertIn("is not advised for this water level and season", reason(18, 12, "Potato"))

    def test_unconfirmed_water_need(self):
        items = recommend_crops(8, 12)["recommended_crops"]
        chickpea = next(c for c in items if c["crop"] == "Chickpea")
        self.assertEqual(chickpea["water_need_detail"], "Low water need, not yet confirmed by an expert")

    def test_season_effect(self):
        for gwl, month, expected in (
            (8, 7, "It's Kharif (monsoon), so rain adds water: crops are suggested as if your water level were High, "
             "one step better than your Moderate reading."),
            (8, 4, "It is Zaid, so crops are suggested as for Limited water, one step worse than your Moderate reading."),
            (8, 12, "It is Rabi, so crops are suggested for your water level as it is: Moderate."),
            (3, 7, "Your water level is already High, so Kharif does not change the suggestions."),
            (55, 4, "Your water level is already Very low, so Zaid does not change the suggestions."),
        ):
            self.assertEqual(recommend_crops(gwl, month)["water_availability"]["season_effect"], expected)

    def test_disclaimer(self):
        self.assertEqual(recommend_crops(8, 1)["disclaimer"], rules.DISCLAIMER)

    def test_zero_depth_note(self):
        for zero in (0, 0.0, -0.0, "0", Decimal(0)):
            notes = recommend_crops(zero, 1)["notes"]
            self.assertEqual(len(notes), 1, zero)
            self.assertIn("check that this reading is correct", notes[0])
        self.assertEqual(recommend_crops(0.01, 1)["notes"], [])


class InputTest(unittest.TestCase):
    def test_decimal_accepted(self):
        result = recommend_crops(Decimal("18.5"), Decimal(12))
        self.assertEqual(result["input"], {"gwl_m_below_ground": 18.5, "month": 12})
        for bad in (Decimal("NaN"), Decimal("sNaN"), Decimal("Infinity")):
            with self.assertRaises(InputError, msg=bad):
                recommend_crops(bad, 1)
            with self.assertRaises(InputError, msg=bad):
                recommend_crops(8, bad)

    def test_odd_number_strings_rejected(self):
        for text in ("1e2", "1_8", "\u0661\u0668", "\uff11\uff18", "1" * 65):
            with self.assertRaises(InputError, msg=ascii(text)):
                recommend_crops(text, 1)
        for text in ("\u0661\u0662", "\u0662\u0660\u0662\u0666-\u0661\u0662-\u0661\u0665", " " * 65 + "12"):
            with self.assertRaises(InputError, msg=ascii(text)):
                recommend_crops(8, text)

    def test_huge_values_raise_input_error(self):
        nested = []
        for _ in range(100_000):
            nested = [nested]
        for bad in (10**5000, nested):
            with self.assertRaises(InputError):
                recommend_crops(bad, bad)

    def test_long_values_are_not_echoed(self):
        with self.assertRaises(InputError) as caught:
            recommend_crops("x" * 100_000, "y" * 100_000)
        self.assertLess(len(str(caught.exception)), 300)


class ApiLimitTest(unittest.TestCase):
    def assert_invalid(self, response):
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["status"], "INVALID_INPUT")
        self.assertLess(len(response.content), 500)

    def test_body_limit(self):
        body = b'{"gwl": 18, "month": 12}'
        at_limit = body + b" " * (MAX_BODY_BYTES - len(body))
        self.assertEqual(client.post("/crop-advice", content=at_limit, headers=JSON).status_code, 200)
        self.assert_invalid(client.post("/crop-advice", content=at_limit + b" ", headers=JSON))

        def chunks():  # no Content-Length header
            for _ in range(100):
                yield b"x" * 1024

        self.assert_invalid(client.post("/crop-advice", content=chunks(), headers=JSON))

    def test_long_query_is_not_echoed(self):
        self.assert_invalid(client.get("/crop-advice?month=1&gwl=" + "x" * 60_000))

    def test_unreadable_bodies(self):
        for body in (b'{"gwl":"\xff"}', b'{"gwl":' + b"1" * 4000 + b"0" * 60 + b"}"):
            self.assert_invalid(client.post("/crop-advice", content=body, headers=JSON))
        deep = b"[" * 2000 + b"]" * 2000
        self.assert_invalid(client.post("/crop-advice", content=b'{"gwl":' + deep[:4000] + b',"month":1}', headers=JSON))

    def test_huge_integer(self):
        # Over Python's 4300-digit parsing limit does not fit in the body limit; the biggest that fits.
        body = b'{"gwl":' + b"1" * 4000 + b',"month":1}'
        self.assert_invalid(client.post("/crop-advice", content=body, headers=JSON))

    def test_mounted_routes_keep_the_limits(self):
        host = FastAPI()
        host.include_router(router, prefix="/api")  # without install_error_handlers
        mounted = TestClient(host)
        self.assert_invalid(mounted.post("/api/crop-advice", content=b"x" * 5000, headers=JSON))
        self.assert_invalid(mounted.post("/api/crop-advice", content=b'{"gwl":"\xff"}', headers=JSON))

    def test_host_auth_errors_pass_through(self):
        def deny():
            raise HTTPException(401, "no token")

        host = FastAPI()
        host.include_router(router, dependencies=[Depends(deny)])
        self.assertEqual(TestClient(host).post("/crop-advice", json={"gwl": 8, "month": 1}).status_code, 401)


if __name__ == "__main__":
    unittest.main()

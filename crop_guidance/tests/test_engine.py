import unittest

from crop_guidance import InputError, recommend_crops

NEED_ORDER = ["Low", "Medium", "High"]


def names(items):
    return [item["crop"] for item in items]


def band(gwl, month=12):
    return recommend_crops(gwl, month)["water_availability"]["band"]


class MonthTest(unittest.TestCase):
    def test_every_month_has_a_season(self):
        for month in range(1, 13):
            self.assertIn(recommend_crops(8, month)["season"]["name"], ("Kharif", "Rabi", "Zaid"), month)
        for month, season in ((7, "Kharif"), (12, "Rabi"), (4, "Zaid")):
            self.assertEqual(recommend_crops(8, month)["season"]["name"], season)

    def test_month_formats(self):
        for month in (12, "12", "Dec", "december", "2026-12-15", 12.0):
            self.assertEqual(recommend_crops(8, month)["input"]["month"], 12, month)
        self.assertEqual(recommend_crops(8, "Sept")["input"]["month"], 9)


class GwlTest(unittest.TestCase):
    def test_band_edges(self):
        edges = {
            0: "High", 4.99: "High", 5: "Moderate", 9.99: "Moderate", 10: "Limited",
            19.99: "Limited", 20: "Low", 39.99: "Low", 40: "Very low", 150: "Very low",
        }
        for gwl, expected in edges.items():
            self.assertEqual(band(gwl), expected, gwl)

    def test_negative_is_read_as_depth(self):
        result = recommend_crops(-18, 12)
        self.assertEqual(result["input"]["gwl_m_below_ground"], 18)
        self.assertEqual(len(result["notes"]), 1)

    def test_numeric_strings_accepted(self):
        for text, depth in (("18", 18), (" -12.5 ", 12.5)):
            self.assertEqual(recommend_crops(text, 12)["input"]["gwl_m_below_ground"], depth, text)
        self.assertEqual(len(recommend_crops(" -12.5 ", 12)["notes"]), 1)

    def test_other_strings_rejected(self):
        for text in ("abc", "", "  ", "18m", "nan", "inf", "500"):
            with self.assertRaises(InputError, msg=repr(text)):
                recommend_crops(text, 12)


class RecommendationTest(unittest.TestCase):
    def test_18m_december(self):
        result = recommend_crops(18, "December")
        for crop in ("Chickpea", "Mustard", "Wheat"):
            self.assertIn(crop, names(result["recommended_crops"]))
        self.assertNotIn("Potato", names(result["recommended_crops"]))
        self.assertIn("Potato", names(result["not_recommended_crops"]))

    def test_rice_in_july(self):
        for gwl in (3, 7):
            self.assertIn("Rice", names(recommend_crops(gwl, 7)["recommended_crops"]), gwl)

    def test_deep_water(self):
        for month in (7, 12, 4):
            result = recommend_crops(55, month)
            self.assertTrue(result["recommended_crops"], month)
            self.assertEqual({c["water_need"] for c in result["recommended_crops"]}, {"Low"}, month)
            self.assertTrue(result["advisories"], month)

    def test_april_limits(self):
        self.assertNotIn("Summer paddy", names(recommend_crops(3, 4)["recommended_crops"]))
        self.assertEqual({c["water_need"] for c in recommend_crops(25, 4)["recommended_crops"]}, {"Low"})

    def test_effective_level_is_clamped(self):
        for gwl, month, expected in ((3, 7, "High"), (55, 4, "Very low")):
            water = recommend_crops(gwl, month)["water_availability"]
            self.assertEqual(water["effective_band"], expected)

    def test_every_depth_and_month(self):
        for gwl in (2, 8, 15, 30, 60):
            for month in range(1, 13):
                with self.subTest(gwl=gwl, month=month):
                    result = recommend_crops(gwl, month)
                    recommended = result["recommended_crops"]
                    self.assertTrue(recommended)
                    for item in recommended + result["not_recommended_crops"]:
                        self.assertTrue(item["reason"].strip(), item["crop"])
                    order = [NEED_ORDER.index(c["water_need"]) for c in recommended]
                    self.assertEqual(order, sorted(order))
                    self.assertTrue(result["disclaimer"])

    def test_cucumber_detail(self):
        items = recommend_crops(8, 4)["recommended_crops"]
        cucumber = next(c for c in items if c["crop"] == "Cucumber")
        self.assertEqual(cucumber["water_need_detail"], "Medium water need, not yet confirmed by an expert")


class BadInputTest(unittest.TestCase):
    def test_rejected(self):
        for gwl, month in (
            (None, 5), ("abc", 5), (8, 13), (8, "Smarch"), (500, 5), (float("nan"), 5), (True, 5),
            (float("inf"), 5), (10**400, 5), (8, True), (8, 1.5), (8, None), (8, "2026-02-30"),
        ):
            with self.subTest(gwl=gwl, month=month), self.assertRaises(InputError):
                recommend_crops(gwl, month)

    def test_all_errors_reported(self):
        with self.assertRaises(InputError) as caught:
            recommend_crops("x", 99)
        self.assertEqual(len(caught.exception.errors), 2)


if __name__ == "__main__":
    unittest.main()

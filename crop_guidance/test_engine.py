import unittest

from crop_guidance import InputError, recommend_crops


class EngineTest(unittest.TestCase):
    def test_month_forms(self):
        for month in (12, 12.0, "12", "Dec", "December", "2026-12-15"):
            self.assertEqual(recommend_crops(8, month)["input"]["month"], 12, month)
        self.assertEqual(recommend_crops(8, "Sept")["input"]["month"], 9)
        for month in (True, 0, 13, 1.5, float("nan"), None, "Decem", "2026-02-30", "20261215"):
            with self.assertRaises(InputError, msg=repr(month)):
                recommend_crops(8, month)

    def test_gwl(self):
        for gwl in (None, True, "8", float("nan"), float("inf"), 201, -201, 10**400):
            with self.assertRaises(InputError, msg=repr(gwl)):
                recommend_crops(gwl, 1)
        result = recommend_crops(-8, 1)
        self.assertEqual(result["input"]["gwl_m_below_ground"], 8)
        self.assertEqual(len(result["notes"]), 1)

    def test_all_errors_collected(self):
        with self.assertRaises(InputError) as caught:
            recommend_crops(None, "x")
        self.assertEqual(len(caught.exception.errors), 2)

    def test_band_edges_and_clamp(self):
        bands = {0: "High", 5: "Moderate", 10: "Limited", 20: "Low", 40: "Very low", 200: "Very low"}
        for gwl, band in bands.items():
            self.assertEqual(recommend_crops(gwl, 1)["water_availability"]["band"], band, gwl)
        self.assertEqual(recommend_crops(1, 7)["water_availability"]["effective_band"], "High")
        self.assertEqual(recommend_crops(50, 4)["water_availability"]["effective_band"], "Very low")


if __name__ == "__main__":
    unittest.main()

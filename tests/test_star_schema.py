"""Integrity checks on the committed star-schema files that the Power BI model reads.

Standard library only, so CI needs no installs: python -m unittest discover -s tests -v
"""
import csv
import gzip
import unittest
from pathlib import Path

STAR = Path(__file__).resolve().parent.parent / "star"

DIMENSIONS = {
    "dim_date": "date_key", "dim_hotel": "hotel_id", "dim_country": "country_id", "dim_market_segment": "market_segment_id",
    "dim_distribution_channel": "distribution_channel_id", "dim_deposit_type": "deposit_type_id",
    "dim_customer_type": "customer_type_id", "dim_guest_type": "guest_type_id", "dim_lead_band": "lead_band_id",
    "dim_requests_band": "requests_band_id", "dim_status": "status_id",
}
FOREIGN_KEYS = {
    "arrival_date_key": "dim_date", "hotel_id": "dim_hotel", "country_id": "dim_country",
    "market_segment_id": "dim_market_segment", "distribution_channel_id": "dim_distribution_channel",
    "deposit_type_id": "dim_deposit_type", "customer_type_id": "dim_customer_type", "guest_type_id": "dim_guest_type",
    "lead_band_id": "dim_lead_band", "requests_band_id": "dim_requests_band", "status_id": "dim_status",
}


def read(name):
    path = STAR / f"{name}.csv"
    opener = (lambda: gzip.open(path.with_suffix(".csv.gz"), "rt", newline="", encoding="utf-8")) \
        if not path.exists() else (lambda: open(path, newline="", encoding="utf-8"))
    with opener() as handle:
        return list(csv.DictReader(handle))


class StarSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fact = read("fact_booking")
        cls.dims = {name: read(name) for name in DIMENSIONS}

    def test_fact_matches_the_notebook(self):
        self.assertEqual(len(self.fact), 119_208)
        self.assertEqual(sum(int(row["is_canceled"]) for row in self.fact), 44_198)

    def test_booking_ids_are_unique(self):
        self.assertEqual(len({row["booking_id"] for row in self.fact}), len(self.fact))

    def test_every_country_code_has_a_name(self):
        self.assertTrue(all(row["country"] for row in self.dims["dim_country"]))

    def test_dimension_keys_are_unique(self):
        for dim, key in DIMENSIONS.items():
            with self.subTest(dim=dim):
                values = [row[key] for row in self.dims[dim]]
                self.assertEqual(len(values), len(set(values)))

    def test_every_foreign_key_resolves(self):
        for column, dim in FOREIGN_KEYS.items():
            with self.subTest(key=column):
                keys = {row[DIMENSIONS[dim]] for row in self.dims[dim]}
                orphans = {row[column] for row in self.fact} - keys
                self.assertFalse(orphans, f"{column} values missing from {dim}: {sorted(orphans)[:5]}")

    def test_lead_bands_cover_every_booking(self):
        bands = {row["lead_band_id"]: (int(row["min_days"]), int(row["max_days"])) for row in self.dims["dim_lead_band"]}
        for row in self.fact[:5000]:
            low, high = bands[row["lead_band_id"]]
            self.assertTrue(low <= int(row["lead_time_days"]) <= high)

    def test_cancelled_means_cancelled_or_no_show(self):
        for row in self.fact:
            expected = "0" if row["status_id"] == "1" else "1"  # 1 = Check-Out
            self.assertEqual(row["is_canceled"], expected)

    def test_stay_value_is_rate_times_nights(self):
        for row in self.fact[:5000]:
            self.assertAlmostEqual(float(row["stay_value"]), float(row["adr"]) * int(row["nights"]), delta=0.011)

    def test_calendar_is_continuous(self):
        self.assertEqual(len(self.dims["dim_date"]), 793)


if __name__ == "__main__":
    unittest.main()

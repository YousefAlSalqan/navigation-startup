"""Check solar geometry and timed-walk exposure against independent references.

Boston sunset reference minutes are from the official NOAA calculator source,
with a two-minute boundary allowance for the standard refraction convention.
These checks concern the astronomical model, never measured street lighting.
"""
from datetime import datetime, timezone
import importlib
import unittest


class DaylightTests(unittest.TestCase):
    """Catch fixed clock cutoffs, wrong longitude signs and departure-only tests."""

    def setUp(self):
        """Fail clearly until the real local solar module exists, without a mock."""
        try:
            self.solar = importlib.import_module("inspector.daylight")
        except ModuleNotFoundError:
            self.fail("Trip-aware solar calculation is not implemented")

    def test_seasons_location_and_explicit_offsets_control_solar_position(self):
        """A fixed local 6pm cutoff must fail Boston winter/summer and longitude."""
        point = [-71.1038, 42.3652]
        winter = self.solar.parse_departure("2026-12-21T17:00:00-05:00")
        summer = self.solar.parse_departure("2026-06-21T17:00:00-04:00")
        self.assertLess(self.solar.solar_elevation(point, winter), -6)
        self.assertGreater(self.solar.solar_elevation(point, summer), 20)
        utc = self.solar.parse_departure("2026-06-21T21:00:00Z")
        self.assertEqual(summer, utc)
        self.assertAlmostEqual(self.solar.solar_elevation(point, summer), self.solar.solar_elevation(point, utc))
        self.assertGreater(self.solar.solar_elevation([-120, 42.3652], winter), 5)
        # NOAA main.js, SHA256 3832956f...54856, calcAzEl without refraction.
        self.assertAlmostEqual(self.solar.solar_elevation(point, self.solar.parse_departure("2024-02-29T18:00:00Z")), 38.01635650705563, places=8)
        # Date/UTC normalization must not discard leap day or offset minutes.
        self.assertEqual(self.solar.parse_departure("2024-02-29T23:30:00+05:30"), datetime(2024, 2, 29, 18, tzinfo=timezone.utc))

    def test_sunset_reference_minutes_are_bracketed(self):
        """Catch sun-centre versus upper-limb thresholds and seasonal drift."""
        point = [-71.1038, 42.3652]
        # NOAA: 2026-12-21 21:14:50.978Z and 2026-06-22 00:24:52.964Z.
        for before, after in (("2026-12-21T16:13:00-05:00", "2026-12-21T16:17:00-05:00"),
                              ("2026-06-21T20:23:00-04:00", "2026-06-21T20:27:00-04:00")):
            self.assertGreater(self.solar.solar_elevation(point, self.solar.parse_departure(before)), -0.833)
            self.assertLess(self.solar.solar_elevation(point, self.solar.parse_departure(after)), -0.833)

    def test_final_ten_minutes_of_twilight_influence_the_whole_walk(self):
        """Catch classifying a 20-minute walk using only its daylight departure."""
        point = [-71.1038, 42.3652]
        route = {"geometry": [point, point, point], "parts": [{"seconds": 600}, {"seconds": 600}]}
        departure = self.solar.parse_departure("2026-12-21T16:05:00-05:00")
        context = self.solar.route_daylight(route, departure)
        self.assertGreater(self.solar.solar_elevation(point, departure), -0.833)
        self.assertGreater(context["night_factor"], 0)
        self.assertLess(context["night_factor"], 1)
        self.assertEqual(context["arrival_utc"], "2026-12-21T21:25:00+00:00")
        self.assertEqual(context["scope"], "whole route")
        self.assertEqual(context["phase"], "twilight")

    def test_full_day_full_night_and_morning_exposure(self):
        """A dawn crossing must retain its dark starting conditions too."""
        point = [-71.1038, 42.3652]
        route = {"geometry": [point, point], "parts": [{"seconds": 1200}]}
        cases = [("2026-06-21T12:00:00-04:00", 0), ("2026-12-21T18:00:00-05:00", 1), ("2026-12-21T06:30:00-05:00", 1)]
        for instant, expected in cases:
            self.assertEqual(self.solar.route_daylight(route, self.solar.parse_departure(instant))["night_factor"], expected)

    def test_supported_departure_can_walk_into_the_following_calendar_year(self):
        """A valid final-minute departure must not fail on its derived arrival."""
        point = [-71.1038, 42.3652]
        route = {"geometry": [point, point], "parts": [{"seconds": 120}]}
        context = self.solar.route_daylight(route, self.solar.parse_departure("2100-12-31T23:59:00Z"))
        self.assertEqual(context["arrival_utc"], "2101-01-01T00:01:00+00:00")
        self.assertEqual(context["night_factor"], 1)

    def test_invalid_times_coordinates_and_trajectory_fail_explicitly(self):
        """Malformed context cannot silently become daylight or server-local time."""
        for value in ("2026-12-21T16:05:00", "not-a-date", "2026-12-21T16:05:00-04:99", "2026-12-21T16:05:00+00:60", "", "0001-01-01T00:00:00+14:00", "9999-12-31T23:59:00-01:00", 123, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.solar.parse_departure(value)
        instant = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for point in ([float("nan"), 42], [-181, 42], [-71, 91], [True, 42]):
            with self.subTest(point=point), self.assertRaises(ValueError):
                self.solar.solar_elevation(point, instant)
        with self.assertRaises(ValueError):
            self.solar.route_daylight({"geometry": [[-71, 42]], "parts": [{"seconds": -1}]}, instant)


if __name__ == "__main__":
    unittest.main()

"""Model tests use transparent fixtures, independent of expected case rankings."""
import unittest

from inspector.evidence import Evidence
from inspector.graph import Edge


def feature_collection(features):
    """Wrap a small source fixture in GeoJSON's actual collection schema."""
    return {"type": "FeatureCollection", "features": features}


class EvidenceTests(unittest.TestCase):
    """Keep coarse crime, unknowns and personal preference semantics explicit."""

    def setUp(self):
        """Prepare one real-shaped area fixture and an intentionally empty light inventory."""
        area = {"type": "Feature", "properties": {"CADRA": 1}, "geometry": {"type": "Polygon", "coordinates": [[[-71.11, 42.35], [-71.09, 42.35], [-71.09, 42.37], [-71.11, 42.37], [-71.11, 42.35]]]}}
        sources = {"police-areas": feature_collection([area]), "city-lights": feature_collection([]), "park-lights": feature_collection([]), "noncity-lights": feature_collection([]), "dcr-lights-bounded": feature_collection([]), "sidewalk-polygons": feature_collection([])}
        records = [{"file_number": "a", "date_of_report": "2026-10-01T00:00:00", "crime": "Street Robbery", "reporting_area": "1", "location": "100 BLOCK EXAMPLE"}]
        self.evidence = Evidence(sources, records, "2026-11-28")
        self.edge = Edge("e", "a", "b", "w", 140, 100, {"highway": "footway", "surface": "asphalt"})
        self.evidence.attach({"e": self.edge}, {"a": [-71.10, 42.36], "b": [-71.099, 42.36]})

    def test_crime_is_an_area_not_an_incident_pin(self):
        """Only actual area geometry and aggregate counts enter the public layer."""
        layer = self.evidence.layers["crime"]
        self.assertEqual(layer["features"][0]["geometry"]["type"], "Polygon")
        self.assertEqual(layer["features"][0]["properties"]["selected_reports"], 1)
        self.assertNotIn("file_number", str(layer))

    def test_unknown_lighting_is_not_labeled_working(self):
        """An empty inventory yields unknown operating status, never a safe-light claim."""
        record = self.evidence.records["e"]
        self.assertEqual(record["lighting"]["operating_status"], "unknown")
        self.assertIsNone(record["lighting"]["nearest_m"])

    def test_night_amplifies_history_but_day_lighting_is_exactly_zero(self):
        """Catch the old identical crime contribution and any daylight lamp penalty."""
        day = self.evidence.breakdown(self.edge, "day")
        night = self.evidence.breakdown(self.edge, "evening")
        self.assertEqual(day["lighting"], 0)
        self.assertGreater(day["historical"], 0)
        self.assertAlmostEqual(night["historical"], 2 * day["historical"])
        self.assertGreater(night["lighting"], 0)
        self.assertEqual(night["walking"], day["walking"])
        self.assertEqual(night["surface"], day["surface"])

    def test_twilight_scales_lighting_and_history_without_editing_source(self):
        """Catch applying twilight only to lamps or overwriting historical records."""
        original = self.evidence.records["e"]["historical"]["value"]
        day = self.evidence.breakdown(self.edge, "day")
        night = self.evidence.breakdown(self.edge, "evening")
        twilight = self.evidence.breakdown(self.edge, "evening", night_factor=0.5)
        self.assertAlmostEqual(twilight["historical"], 1.5 * day["historical"])
        self.assertAlmostEqual(twilight["lighting"], 0.5 * night["lighting"])
        self.assertEqual(self.evidence.records["e"]["historical"]["value"], original)
        for factor in (-0.1, 1.1, float("nan"), float("inf"), True):
            with self.subTest(factor=factor), self.assertRaises(ValueError):
                self.evidence.breakdown(self.edge, "evening", night_factor=factor)

    def test_serialization_retains_edge_evidence(self):
        """Compact record references must survive a build/server round trip."""
        restored = Evidence.from_dict(self.evidence.to_dict())
        self.assertEqual(restored.records, self.evidence.records)

    def test_familiarity_changes_only_its_own_nonnegative_contribution(self):
        """Familiarity cannot discount the physical floor or edit crime evidence."""
        known = self.evidence.breakdown(self.edge, "evening", {"e"})
        unknown = self.evidence.breakdown(self.edge, "evening", {"different"})
        self.assertEqual(known["historical"], unknown["historical"])
        self.assertEqual(known["lighting"], unknown["lighting"])
        self.assertEqual(known["familiarity"], 0)
        self.assertGreater(unknown["familiarity"], 0)
        self.assertGreaterEqual(known["total"], self.edge.seconds)
        self.assertEqual(self.evidence.breakdown(self.edge, "evening", set())["familiarity"], 0)

    def test_segmentation_with_uniform_evidence_does_not_multiply_penalties(self):
        """Partial-edge cost scales with its physical duration, not number of pieces."""
        half = Edge("e~0", "a", "v", "w", 70, 50, self.edge.tags, "e")
        total = self.evidence.breakdown(self.edge, "evening", set())["total"]
        self.assertAlmostEqual(self.evidence.breakdown(half, "evening", set())["total"] * 2, total)

    def test_foreign_area_is_unknown_not_crime_free(self):
        """Absence of Cambridge coverage cannot create a zero-crime inference."""
        outside = Edge("outside", "x", "y", "w", 140, 100, {})
        self.evidence.attach({"outside": outside}, {"x": [-71.08, 42.34], "y": [-71.079, 42.34]})
        history = self.evidence.records["outside"]["historical"]
        self.assertEqual(history["status"], "outside Cambridge coverage")
        self.assertEqual(history["value"], 0.5)


if __name__ == "__main__":
    unittest.main()

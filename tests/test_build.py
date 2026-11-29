"""Check source ring assembly and destination-selection invariants without network."""
import unittest

from inspector.build import CENTRAL, join_rings, nearest_park_entry, resolve_address, route_case
from inspector.evidence import Evidence, collection
from inspector.graph import Graph, NoPath


class BuildTests(unittest.TestCase):
    """Source gaps and policy ambiguity must be visible rather than fabricated."""

    def test_rings_join_by_identity_and_fail_on_gap(self):
        """Reversed member ways work, but near coordinates cannot close missing IDs."""
        self.assertEqual(join_rings([[1, 2], [1, 3], [2, 3]]), [[1, 2, 3, 1]])
        with self.assertRaises(ValueError):
            join_rings([[1, 2], [2, 3]])

    def test_primary_address_does_not_silently_choose_an_entrance(self):
        """Case resolution requires one unique primary source coordinate."""
        def feature(point):
            return {"properties": {"Full_Addr": "10 Example St", "Entry": "Primary"}, "geometry": {"coordinates": point}}
        self.assertEqual(resolve_address(" 10 EXAMPLE St ", [feature([1, 2])]), [1, 2])
        with self.assertRaises(ValueError):
            resolve_address("10 Example St", [feature([1, 2]), feature([2, 3])])

    def test_evening_park_destination_routes_with_the_lighting_objective(self):
        """The founder removed the blanket hold, so evening must reach real search."""
        start, target = CENTRAL, [CENTRAL[0] + 0.0001, CENTRAL[1]]
        graph = Graph.from_osm({"elements": [
            {"type": "node", "id": 1, "lon": start[0], "lat": start[1]},
            {"type": "node", "id": 2, "lon": target[0], "lat": target[1]},
            {"type": "way", "id": 10, "nodes": [1, 2], "tags": {"highway": "footway", "surface": "concrete"}},
        ]})
        sources = {name: collection([]) for name in ("police-areas", "city-lights", "park-lights", "noncity-lights", "dcr-lights-bounded", "sidewalk-polygons")}
        evidence = Evidence(sources, [], "2026-11-28")
        evidence.attach(graph.edges, graph.nodes)
        case = {"id": "central-esplanade", "origin": {"point": start}, "destination": {"point": target}}
        day = route_case(graph, evidence, case, "day", verify=True)
        try:
            evening = route_case(graph, evidence, case, "evening", verify=True)
        except NoPath as error:
            self.fail(f"Evening inspection routing is still blocked: {error}")
        self.assertTrue(evening["segments"])
        self.assertEqual(evening["scenario"], "evening")
        self.assertEqual(evening["distance_m"], day["distance_m"])
        self.assertGreater(evening["totals"]["lighting"], 0)
        self.assertGreater(evening["cost"], day["cost"])
        self.assertEqual(evening["verification"]["cost_difference"], 0)

    def test_bridge_projection_is_not_a_ground_park_entrance(self):
        """Select the connected ramp's ground end instead of its polygon overlap."""
        nodes = [{"type": "node", "id": index + 1, "lon": CENTRAL[0], "lat": CENTRAL[1] - index * 0.0001} for index in range(4)]
        graph = Graph.from_osm({"elements": nodes + [
            {"type": "way", "id": 10, "nodes": [1, 2, 3], "tags": {"highway": "footway", "bridge": "yes", "layer": "1"}},
            {"type": "way", "id": 11, "nodes": [3, 4], "tags": {"highway": "footway"}},
        ]})
        park = {"type": "Polygon", "coordinates": [[[-71.104, 42.3648], [-71.103, 42.3648], [-71.103, 42.36515], [-71.104, 42.36515], [-71.104, 42.3648]]]}
        entry, _ = nearest_park_entry(graph, park)
        self.assertEqual(entry["node_id"], "3")
        self.assertIn("ground park path", entry["method"])


if __name__ == "__main__":
    unittest.main()

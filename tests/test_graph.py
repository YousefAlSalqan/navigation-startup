"""Behavior tests for topology, true edge identity and shortest-path correctness.

These synthetic fixtures test the algorithm's contract. Actual source coverage
and physical correctness are recorded separately by the build and case audit.
"""
import unittest

from inspector.graph import Edge, Graph, NoPath


def osm_fixture(ways):
    """Return small geographic OSM fixtures without pretending they are real data."""
    nodes = [
        {"type": "node", "id": 1, "lon": -71.10, "lat": 42.36},
        {"type": "node", "id": 2, "lon": -71.099, "lat": 42.36},
        {"type": "node", "id": 3, "lon": -71.099, "lat": 42.361},
        {"type": "node", "id": 4, "lon": -71.10, "lat": 42.361},
    ]
    return {"elements": nodes + [dict(type="way", **way) for way in ways]}


class GraphTests(unittest.TestCase):
    """Pin graph semantics independently of source download or browser code."""

    def test_parallel_edges_preserve_selected_identity(self):
        """A shorter ramp/stair choice cannot disappear in a simple-graph collapse."""
        graph = Graph.from_osm(osm_fixture([
            {"id": 10, "nodes": [1, 2], "tags": {"highway": "steps"}},
            {"id": 11, "nodes": [1, 2], "tags": {"highway": "footway"}},
        ]))
        route = graph.route("1", "2")
        self.assertTrue(all(graph.edges[key].way_id == "11" for key in route["edge_ids"]))
        self.assertGreater(len(route["edge_ids"]), 1)  # Evidence subdivisions retain the selected source way.

    def test_long_geometry_is_sampled_without_joining_parallel_ways(self):
        """Sampling limits midpoint spillover, and derived nodes retain source lineage."""
        graph = Graph.from_osm(osm_fixture([
            {"id": 10, "nodes": [1, 2], "tags": {"highway": "footway"}},
            {"id": 11, "nodes": [1, 2], "tags": {"highway": "footway"}},
        ]))
        self.assertLessEqual(max(edge.length_m for edge in graph.edges.values()), 20.01)
        samples = [key for key in graph.nodes if key.startswith("sample:")]
        self.assertTrue(samples)
        for key in samples:
            self.assertEqual(len({graph.edges[e].way_id for e in graph.adjacency[key]}), 1)

    def test_pedestrian_access_and_vehicle_direction_are_distinct(self):
        """A car one-way is not a pedestrian one-way; foot=no stays excluded."""
        graph = Graph.from_osm(osm_fixture([
            {"id": 10, "nodes": [1, 2], "tags": {"highway": "residential", "oneway": "yes"}},
            {"id": 11, "nodes": [2, 3], "tags": {"highway": "footway", "foot": "no"}},
        ]))
        self.assertGreater(graph.route("2", "1")["seconds"], 0)
        self.assertNotIn("3", graph.nodes)

    def test_foot_oneway_and_conditional_access_are_conservative(self):
        """Static routing excludes unsupported conditional access and honors foot direction."""
        graph = Graph.from_osm(osm_fixture([
            {"id": 10, "nodes": [1, 2], "tags": {"highway": "footway", "oneway:foot": "yes"}},
            {"id": 11, "nodes": [2, 3], "tags": {"highway": "footway", "access:conditional": "no @ (20:00-06:00)"}},
        ]))
        with self.assertRaises(NoPath):
            graph.route("2", "1")
        self.assertNotIn("3", graph.nodes)

    def test_astar_and_dijkstra_agree_under_nonnegative_preferences(self):
        """Changing per-edge preference must preserve the lower bound and optimal cost."""
        graph = Graph.from_osm(osm_fixture([
            {"id": 10, "nodes": [1, 2, 3], "tags": {"highway": "footway"}},
            {"id": 11, "nodes": [1, 4, 3], "tags": {"highway": "footway"}},
        ]))
        cost = lambda edge: edge.seconds * (4 if edge.way_id == "10" else 1)
        astar = graph.route("1", "3", metric="combined", cost_fn=cost)
        reference = graph.route("1", "3", metric="combined", cost_fn=cost, use_heuristic=False)
        self.assertAlmostEqual(astar["cost"], reference["cost"])
        self.assertTrue(all(graph.edges[key].way_id == "11" for key in astar["edge_ids"]))

    def test_partial_edge_endpoints_do_not_charge_whole_segment(self):
        """Two points on one directed segment pay only their intervening portion."""
        graph = Graph.from_osm(osm_fixture([
            {"id": 10, "nodes": [1, 2], "tags": {"highway": "footway", "oneway:foot": "yes"}},
        ]))
        route = graph.route_points([-71.09975, 42.36], [-71.09925, 42.36])
        full = graph.route("1", "2")
        self.assertAlmostEqual(route["distance_m"], full["distance_m"] / 2, delta=0.1)
        with self.assertRaises(NoPath):
            graph.route_points([-71.09925, 42.36], [-71.09975, 42.36])

    def test_cost_below_time_floor_is_rejected(self):
        """Even a positive discount can invalidate the declared heuristic contract."""
        graph = Graph.from_osm(osm_fixture([
            {"id": 10, "nodes": [1, 2], "tags": {"highway": "footway"}},
        ]))
        with self.assertRaises(ValueError):
            graph.route("1", "2", metric="combined", cost_fn=lambda edge: edge.seconds / 2)

    def test_known_endpoint_anchor_cannot_jump_between_disconnected_levels(self):
        """Coincident coordinates do not connect a bridge to a disconnected way below."""
        nodes = {"a": [-71.1, 42.36], "b": [-71.0999, 42.36], "c": [-71.1, 42.36], "d": [-71.0999, 42.36]}
        graph = Graph(nodes, {"upper": Edge("upper", "a", "b", "1", 10, 10, {}), "lower": Edge("lower", "c", "d", "2", 10, 10, {})})
        with self.assertRaises(NoPath):
            graph.route_points(nodes["a"], nodes["d"], start_edge_id="upper", target_edge_id="lower")

    def test_uncredentialed_routes_exclude_restricted_shortcuts(self):
        """Permit/destination/customer restrictions cannot silently become through travel."""
        for restriction in ("permit", "destination", "customers", "employees"):
            with self.subTest(restriction=restriction):
                graph = Graph.from_osm(osm_fixture([
                    {"id": 10, "nodes": [1, 2], "tags": {"highway": "footway", "foot": restriction}},
                    {"id": 11, "nodes": [1, 4, 3, 2], "tags": {"highway": "footway"}},
                ]))
                self.assertTrue(all(graph.edges[key].way_id == "11" for key in graph.route("1", "2")["edge_ids"]))

    def test_restricted_or_timed_nodes_block_the_shortcut(self):
        """Apply pedestrian precedence at nodes as well as ways, without timing guesses."""
        for restriction in ({"access": "permit"}, {"access": "customers"}, {"foot": "employees"}, {"foot:conditional": "no @ (20:00-06:00)"}, {"opening_hours": "09:00-17:00"}):
            with self.subTest(tags=restriction):
                source = osm_fixture([
                    {"id": 10, "nodes": [1, 2, 3], "tags": {"highway": "footway"}},
                    {"id": 11, "nodes": [1, 4, 3], "tags": {"highway": "footway"}},
                ])
                source["elements"][1]["tags"] = restriction
                graph = Graph.from_osm(source)
                self.assertTrue(all(graph.edges[key].way_id == "11" for key in graph.route("1", "3")["edge_ids"]))
        source = osm_fixture([{"id": 10, "nodes": [1, 2], "tags": {"highway": "footway"}}])
        source["elements"][1]["tags"] = {"access": "private", "foot": "yes"}
        self.assertGreater(Graph.from_osm(source).route("1", "2")["seconds"], 0)

    def test_separately_mapped_sidewalks_do_not_route_along_the_carriageway(self):
        """Exclude longitudinal road geometry but retain explicitly mapped crossings."""
        graph = Graph.from_osm(osm_fixture([
            {"id": 10, "nodes": [1, 2], "tags": {"highway": "primary", "sidewalk": "separate"}},
            {"id": 11, "nodes": [1, 2], "tags": {"highway": "footway", "footway": "crossing"}},
        ]))
        self.assertFalse(any(edge.way_id == "10" for edge in graph.edges.values()))
        self.assertTrue(graph.route("1", "2")["edge_ids"])


if __name__ == "__main__":
    unittest.main()

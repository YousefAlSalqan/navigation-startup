"""Exercise the actual loopback handler with isolated synthetic graph/state data."""
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from http.server import ThreadingHTTPServer

from inspector.evidence import Evidence, collection
from inspector.geo import SpatialIndex, coordinate_bounds
from inspector.graph import Graph
from inspector.acquire import digest, save_json
from inspector.build import BUILD_CODE
from inspector.server import MAX_BODY, Store, make_handler, parse_bbox, safe_csv, validate_build


class ServerTests(unittest.TestCase):
    """Real HTTP checks cover local privacy, input validation and persisted preferences."""

    @classmethod
    def setUpClass(cls):
        """Start an ephemeral loopback server without touching actual local review state."""
        cls.temp = tempfile.TemporaryDirectory()
        store = Store.__new__(Store)
        store.graph = Graph.from_osm({"elements": [
            {"type": "node", "id": 1, "lon": -71.1, "lat": 42.36},
            {"type": "node", "id": 2, "lon": -71.099, "lat": 42.36},
            {"type": "way", "id": 10, "nodes": [1, 2], "tags": {"highway": "footway", "name": "=UNTRUSTED()", "surface": "asphalt"}},
        ]})
        sources = {name: collection([]) for name in ("police-areas", "city-lights", "park-lights", "noncity-lights", "dcr-lights-bounded", "sidewalk-polygons")}
        store.evidence = Evidence(sources, [], "2026-11-28")
        store.evidence.attach(store.graph.edges, store.graph.nodes)
        store.cases = {"test": {"id": "test", "private": True, "origin": {"point": [-71.1, 42.36]}, "destination": {"point": [-71.099, 42.36]}}}
        store.manifest, store.snapshot = {"fixture": "isolated test", "osm_source_timestamp": "test fixture"}, "fixture-sha"
        store.osm_snapshot = "fixture-osm-sha"
        store.layers = store.evidence.layers
        store.indexes = {key: SpatialIndex(value["features"], lambda f: coordinate_bounds(f["geometry"]["coordinates"])) for key, value in store.layers.items()}
        store.node_index = SpatialIndex(list(store.graph.nodes.items()), lambda item: (*item[1], *item[1]))
        store.lock = threading.Lock()
        store.state_path = Path(cls.temp.name) / "state.json"
        store.state = {"snapshot": store.snapshot, "known_edges": [], "flags": []}
        store.history = {store.snapshot: store.state}
        cls.store = store
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(store))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        """Release the test listener and isolated files after actual requests finish."""
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        cls.temp.cleanup()

    def request(self, path, payload=None, headers=None):
        """Return both success and HTTP-error responses for explicit assertions."""
        data = None if payload is None else json.dumps(payload).encode()
        request = Request(self.base + path, data=data, headers={"Content-Type": "application/json", **(headers or {})})
        try:
            response = urlopen(request, timeout=5)
        except HTTPError as error:
            response = error
        with response:
            return response.status, response.headers, response.read()

    def test_local_host_and_origin_are_required(self):
        """An external site cannot rebind or write through the private loopback API."""
        self.assertEqual(self.request("/api/status", headers={"Host": "attacker.example"})[0], 403)
        self.assertEqual(self.request("/api/route", {"case_id": "test"}, {"Origin": "https://attacker.example"})[0], 403)

    def test_raw_files_and_arbitrary_paths_are_not_served(self):
        """Only the static allowlist and explicit API resources can be downloaded."""
        for path in ("/.local/private-cases.json", "/../.local/raw/cambridge-crime.json", "/inspector/server.py"):
            self.assertEqual(self.request(path)[0], 404)

    def test_route_and_csv_preserve_physical_values_and_escape_text(self):
        """The live handler computes a route and exports spreadsheet-safe source names."""
        status, headers, raw = self.request("/api/route", {"case_id": "test", "scenario": "day"})
        self.assertEqual(status, 200)
        route = json.loads(raw)
        self.assertGreater(route["cost"], route["seconds"])
        self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
        status, _, body = self.request("/api/export/segments.csv?case_id=test&scenario=day")
        self.assertEqual(status, 200)
        self.assertIn("'=UNTRUSTED()", body.decode("utf-8-sig"))

    def test_automatic_route_uses_explicit_instant_and_exports_the_same_context(self):
        """Catch losing departure/factor at the HTTP boundary or export link."""
        payload = {"case_id": "test", "scenario": "auto", "departure_at": "2026-12-21T18:00:00-05:00"}
        status, _, raw = self.request("/api/route", payload)
        self.assertEqual(status, 200)
        route = json.loads(raw)
        self.assertEqual(route["temporal"]["night_factor"], 1)
        self.assertEqual(route["temporal"]["departure_utc"], "2026-12-21T23:00:00+00:00")
        status, _, raw = self.request("/api/export/route.geojson?" + urlencode(payload))
        self.assertEqual(status, 200)
        exported = json.loads(raw)["features"][0]["properties"]
        self.assertEqual(exported["cost"], route["cost"])
        self.assertEqual(exported["temporal"], route["temporal"])
        for invalid in ("2026-12-21T18:00:00", "not-a-date", "0001-01-01T00:00:00+14:00", "9999-12-31T23:59:00-01:00", 123):
            self.assertEqual(self.request("/api/route", {**payload, "departure_at": invalid})[0], 400)

    def test_edge_inspection_retains_twilight_factor_and_rejects_invalid_factor(self):
        """Catch inspecting a twilight route using forced full-night component costs."""
        key = next(iter(self.store.graph.edges))
        status, _, raw = self.request("/api/edge?" + urlencode({"id": key, "scenario": "evening", "night_factor": 0.5}))
        self.assertEqual(status, 200)
        inspected = json.loads(raw)
        day = self.store.evidence.breakdown(self.store.graph.edges[key], "day")
        self.assertAlmostEqual(inspected["costs"]["historical"], 1.5 * day["historical"])
        self.assertEqual(inspected["costs"]["factors"]["night_factor"], 0.5)
        self.assertEqual(self.request("/api/edge?" + urlencode({"id": key, "scenario": "evening", "night_factor": "NaN"}))[0], 400)
        self.assertEqual(self.request("/api/edge?" + urlencode({"id": key, "scenario": "evening", "night_factor": ""}))[0], 400)
        self.assertEqual(self.request("/api/export/route.geojson?case_id=test&scenario=auto&departure_at=")[0], 400)

    def test_exports_and_inspection_reject_changed_familiarity_context(self):
        """A second tab cannot silently change the route snapshot being exported."""
        payload = {"case_id": "test", "scenario": "auto", "departure_at": "2026-12-21T18:00:00-05:00"}
        status, _, raw = self.request("/api/route", payload)
        self.assertEqual(status, 200)
        displayed = json.loads(raw)
        self.assertIn("context_token", displayed)
        query = {**payload, "context_token": displayed["context_token"]}
        key = next(iter(self.store.graph.edges))
        # Notes do not change routing preferences and must not invalidate a download.
        self.request("/api/flags", {"edge_id": key, "note": "Snapshot consistency fixture"})
        self.assertEqual(self.request("/api/export/route.geojson?" + urlencode(query))[0], 200)
        self.request("/api/familiarity", {"known_edges": [key]})
        try:
            for endpoint in ("route.geojson", "segments.csv"):
                status, _, raw = self.request("/api/export/" + endpoint + "?" + urlencode(query))
                self.assertEqual(status, 409)
                self.assertIn("Recalculate", json.loads(raw)["error"])
            self.assertEqual(self.request("/api/edge?" + urlencode({"id": key, "scenario": "evening", "night_factor": 1, "context_token": displayed["context_token"]}))[0], 409)
        finally:
            self.request("/api/familiarity", {"known_edges": []})
        with patch.dict(self.store.manifest, {"fixture": "changed accepted source semantics"}):
            self.assertEqual(self.request("/api/export/route.geojson?" + urlencode(query))[0], 409)

    def test_invalid_profile_and_bbox_fail_without_state_changes(self):
        """Invalid input must neither broaden spatial scope nor persist unknown edge IDs."""
        before = json.dumps(self.store.state)
        self.assertEqual(self.request("/api/familiarity", {"known_edges": ["nonexistent"]})[0], 400)
        self.assertEqual(self.request("/api/layers/graph?bbox=NaN,0,1,2")[0], 400)
        self.assertEqual(json.dumps(self.store.state), before)

    def test_json_body_and_local_note_limits_are_enforced(self):
        """Foreign form encodings, oversized bodies and empty flags must fail visibly."""
        self.assertEqual(self.request("/api/route", {}, {"Content-Type": "text/plain"})[0], 415)
        self.assertEqual(self.request("/api/route", {}, {"Content-Length": str(MAX_BODY + 1)})[0], 415)
        key = next(iter(self.store.graph.edges))
        self.assertEqual(self.request("/api/flags", {"edge_id": key, "note": " "})[0], 400)
        self.assertEqual(self.request("/api/flags", {"edge_id": key, "note": "x" * 1001})[0], 400)

    def test_familiarity_persists_both_directions_without_editing_evidence(self):
        """The explicit local preference has separate state and reversible behavior."""
        key = next(iter(self.store.graph.edges))
        evidence_before = json.dumps(self.store.evidence.records, sort_keys=True)
        status, _, body = self.request("/api/familiarity", {"known_edges": [key]})
        self.assertEqual(status, 200)
        self.assertEqual(len(json.loads(body)["known_edges"]), 2)
        self.assertGreater(json.loads(body)["revision"], 0)
        self.assertTrue(self.store.state_path.exists())
        self.assertEqual(json.dumps(self.store.evidence.records, sort_keys=True), evidence_before)
        self.request("/api/familiarity", {"known_edges": []})

    def test_review_note_remains_plain_data(self):
        """Potential HTML is stored as a local observation and never interpreted."""
        key = next(iter(self.store.graph.edges))
        status, _, body = self.request("/api/flags", {"edge_id": key, "note": "<script>alert(1)</script>"})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["flags"][-1]["status"], "unverified observation")

    def test_csv_and_bbox_helpers_reject_ambiguous_inputs(self):
        """Spreadsheet triggers and nonlocal extents are trust-boundary cases."""
        self.assertTrue(safe_csv("  +cmd").startswith("'"))
        with self.assertRaises(ValueError):
            parse_bbox("-180,-90,180,90")

    def test_mixed_build_products_are_rejected_at_startup(self):
        """A partial rebuild cannot silently serve old cases against a new graph."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            built = root / "built"
            built.mkdir()
            manifest = root / "data" / "source-manifest.json"
            save_json(manifest, {"fixture": True})
            products = {}
            for name in ("graph.json", "evidence.json", "cases.json", "park.json", "reports.json", "centerlines.json"):
                save_json(built / name, {"fixture": name})
                products[name] = digest(built / name)
            code = {}
            for name in BUILD_CODE:
                path = root / name
                path.parent.mkdir(exist_ok=True)
                path.write_text("fixture source", encoding="utf-8")
                code[name] = digest(path)
            save_json(built / "build-manifest.json", {"products": products, "public_manifest_sha256": digest(manifest), "build_code": code})
            with patch("inspector.server.ROOT", root), patch("inspector.server.BUILT", built):
                validate_build()
                save_json(built / "graph.json", {"changed": True})
                with self.assertRaisesRegex(ValueError, "graph.json changed"):
                    validate_build()

    def test_failed_review_write_does_not_commit_in_memory(self):
        """A disk failure must not announce or retain a note that was never persisted."""
        key = next(iter(self.store.graph.edges))
        before = json.dumps(self.store.state, sort_keys=True)
        with patch("inspector.server.save_json", side_effect=OSError("disk unavailable")):
            with self.assertRaises(OSError):
                self.store.update_state({"edge_id": key, "note": "Must not survive failed persistence"}, "flags")
        self.assertEqual(json.dumps(self.store.state, sort_keys=True), before)

    def test_refresh_preserves_prior_snapshot_observations(self):
        """Saving against a new graph must retain readable, identified old notes."""
        with tempfile.TemporaryDirectory() as directory:
            state_path = Path(directory) / "review.json"
            old = {"snapshot": "previous-snapshot", "known_edges": [], "flags": [{"edge_id": "old-edge", "note": "Prior field observation", "created_utc": "2026-01-01", "status": "unverified observation"}]}
            save_json(state_path, old)
            real_read = json.loads
            def read(path):
                """Supply only isolated graph/catalog fixtures to the real Store initializer."""
                path = Path(path)
                if path == state_path:
                    return real_read(path.read_text(encoding="utf-8"))
                if path.name == "source-manifest.json":
                    return {"sources": [{"id": "osm-network", "sha256": "new-snapshot"}]}
                if path.name == "cases.json":
                    return self.store.cases
                return collection([])
            with patch("inspector.server.validate_build"), patch("inspector.server.read_json", side_effect=read), patch("inspector.server.Graph.from_dict", return_value=self.store.graph), patch("inspector.server.Evidence.from_dict", return_value=self.store.evidence):
                refreshed = Store(state_path)
            key = next(iter(self.store.graph.edges))
            refreshed.update_state({"edge_id": key, "note": "New snapshot note"}, "flags")
            self.assertIn("Prior field observation", state_path.read_text(encoding="utf-8"))
            self.assertIn("previous-snapshot", json.dumps(refreshed.status()))
            original_audit = dict(self.store.graph.audit)
            try:
                self.store.graph.audit = {**original_audit, "import_code_sha256": {"graph.py": "changed semantics"}}
                with patch("inspector.server.validate_build"), patch("inspector.server.read_json", side_effect=read), patch("inspector.server.Graph.from_dict", return_value=self.store.graph), patch("inspector.server.Evidence.from_dict", return_value=self.store.evidence):
                    changed_code = Store(state_path)
                self.assertNotEqual(changed_code.snapshot, refreshed.snapshot)
                self.assertIn("New snapshot note", json.dumps(changed_code.status()))
            finally:
                self.store.graph.audit = original_audit

    def test_displayed_centerlines_come_from_the_completed_build(self):
        """A new raw download must not replace a layer under old snapshot provenance."""
        def read(path):
            """Give distinguishable raw/build features to the real store constructor."""
            path = Path(path)
            if path.name == "source-manifest.json":
                return {"sources": [{"id": "osm-network", "sha256": "fixture-sha"}]}
            if path.name == "cases.json":
                return self.store.cases
            if "centerlines" in path.name:
                return collection([{"type": "Feature", "geometry": {"type": "LineString", "coordinates": [[-71.1, 42.36], [-71.099, 42.36]]}, "properties": {"origin": "built" if path.suffix == ".json" else "raw"}}])
            return collection([])
        with tempfile.TemporaryDirectory() as directory, patch("inspector.server.validate_build"), patch("inspector.server.read_json", side_effect=read), patch("inspector.server.Graph.from_dict", return_value=self.store.graph), patch("inspector.server.Evidence.from_dict", return_value=self.store.evidence):
            store = Store(Path(directory) / "state.json")
        self.assertEqual(store.layers["centerlines"]["features"][0]["properties"]["origin"], "built")

    def test_bounded_graph_and_edge_evidence_exports_keep_identity(self):
        """Independent inspection downloads retain direction, geometry and provenance."""
        status, _, body = self.request("/api/export/layer.geojson?layer=graph&bbox=-71.101,42.359,-71.098,42.361")
        graph = json.loads(body)
        self.assertEqual(status, 200)
        self.assertEqual(len(graph["features"][0]["properties"]["directed_edges"]), 2)
        self.assertIn("provenance", graph)
        key = next(iter(self.store.graph.edges))
        status, _, body = self.request("/api/export/edge.geojson?" + urlencode({"id": key, "scenario": "day"}))
        edge = json.loads(body)["features"][0]
        self.assertEqual(status, 200)
        self.assertEqual(edge["properties"]["edge"]["id"], key)
        self.assertEqual(edge["properties"]["evidence"]["lighting"]["operating_status"], "unknown")


if __name__ == "__main__":
    unittest.main()

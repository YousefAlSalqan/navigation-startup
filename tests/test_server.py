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
        store.manifest, store.snapshot = {"fixture": "isolated test"}, "fixture-sha"
        store.layers = store.evidence.layers
        store.indexes = {key: SpatialIndex(value["features"], lambda f: coordinate_bounds(f["geometry"]["coordinates"])) for key, value in store.layers.items()}
        store.node_index = SpatialIndex(list(store.graph.nodes.items()), lambda item: (*item[1], *item[1]))
        store.lock = threading.Lock()
        store.state_path = Path(cls.temp.name) / "state.json"
        store.state = {"snapshot": store.snapshot, "known_edges": [], "flags": []}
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
            for name in ("graph.json", "evidence.json", "cases.json", "park.json", "reports.json"):
                save_json(built / name, {"fixture": name})
                products[name] = digest(built / name)
            save_json(built / "build-manifest.json", {"products": products, "public_manifest_sha256": digest(manifest)})
            with patch("inspector.server.ROOT", root), patch("inspector.server.BUILT", built):
                validate_build()
                save_json(built / "graph.json", {"changed": True})
                with self.assertRaisesRegex(ValueError, "graph.json changed"):
                    validate_build()


if __name__ == "__main__":
    unittest.main()

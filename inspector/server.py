"""Loopback-only HTTP API and static map inspector, using Python's standard library.

The server exposes a fixed set of routes, never an arbitrary filesystem path.
Raw incident snapshots and private configuration are not downloadable. Route
exports can contain the locally selected private journey, so they stay local.
This development service is not intended for Internet exposure.
"""
import argparse
import csv
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import math
import mimetypes
from pathlib import Path
import threading
from urllib.parse import parse_qs, urlsplit

from .acquire import ROOT, digest, save_json
from .build import BUILD_CODE, BUILT, read_json, route_case
from .evidence import Evidence, collection
from .geo import SpatialIndex, coordinate_bounds, xy
from .graph import Graph, NoPath

WEB = ROOT / "web"
STATIC = {"/": "index.html", "/app.js": "app.js", "/styles.css": "styles.css",
          "/vendor/leaflet/leaflet.js": "vendor/leaflet/leaflet.js", "/vendor/leaflet/leaflet.css": "vendor/leaflet/leaflet.css"}
MAX_BODY = 1_000_000
LAYER_LIMIT = 12_000


class StaleRouteContext(ValueError):
    """A displayed recommendation belongs to different source/profile inputs."""


def safe_csv(value):
    """Prevent spreadsheet formula execution when exporting untrusted source text."""
    text = str(value)
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text


class Store:
    """One prepared snapshot plus small, separately persisted local review state."""

    def __init__(self, state_path=None):
        """Load actual build products and index display layers once at startup."""
        validate_build()
        self.graph = Graph.from_dict(read_json(BUILT / "graph.json"))
        self.evidence = Evidence.from_dict(read_json(BUILT / "evidence.json"))
        self.cases = read_json(BUILT / "cases.json")
        self.manifest = read_json(ROOT / "data" / "source-manifest.json")
        self.osm_snapshot = next(row["sha256"] for row in self.manifest["sources"] if row["id"] == "osm-network")
        identity = {"osm": self.osm_snapshot, "import_code": self.graph.audit.get("import_code_sha256", {}), "sampling": self.graph.audit.get("max_sampling_segment_m")}
        self.snapshot = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
        self.layers = {**self.evidence.layers, "park": read_json(BUILT / "park.json"),
                       "centerlines": read_json(BUILT / "centerlines.json")}
        self.indexes = {key: SpatialIndex(value["features"], lambda f: coordinate_bounds(f["geometry"]["coordinates"])) for key, value in self.layers.items()}
        self.node_index = SpatialIndex(list(self.graph.nodes.items()), lambda item: (*item[1], *item[1]))
        self.lock = threading.Lock()
        self.state_path = Path(state_path) if state_path else ROOT / ".local" / "review-state.json"
        saved = read_json(self.state_path) if self.state_path.exists() else {}
        if "snapshots" in saved:
            self.history = saved["snapshots"]
        elif saved.get("snapshot"):
            self.history = {saved["snapshot"]: saved}
        else:
            self.history = {}
        self.state = self.history.get(self.snapshot, {"snapshot": self.snapshot, "known_edges": [], "flags": []})

    def status(self):
        """Expose source/catalog status and case metadata only to the loopback UI."""
        with self.lock:
            state = json.loads(json.dumps(self.state))
            previous = [{"snapshot": key, "known_edge_count": len(value["known_edges"]), "flags": value["flags"]} for key, value in self.history.items() if key != self.snapshot]
        return {"cases": list(self.cases.values()), "manifest": self.manifest, "state": state,
                "previous_snapshots": previous, "layer_names": ["graph", "nodes", *self.layers], "privacy": "Residential case and review state are local and ignored by Git."}

    def validate_edges(self, values):
        """Validate a bounded, snapshot-specific set before using personal preferences."""
        if not isinstance(values, list) or len(values) > 10_000 or any(not isinstance(key, str) or key not in self.graph.edges for key in values):
            raise ValueError("known_edges must contain at most 10,000 current graph edge IDs")
        return set(values)

    def context_token(self, known, expected=None):
        """Bind downloads/inspection to source semantics and actual familiarity.

        Notes do not change the token. A profile or accepted-build change does.
        Capture known edges before checking so concurrent writes cannot change
        the inputs mid-calculation. This token is a consistency check, not auth.
        """
        identity = {"manifest": self.manifest, "known_edges": sorted(known)}
        token = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
        if expected is not None:
            if not isinstance(expected, str) or not expected:
                raise ValueError("Context token must be nonempty text")
            if token != expected:
                raise StaleRouteContext("Routing context changed. Recalculate this journey before downloading or inspecting it.")
        return token

    def route(self, payload):
        """Calculate one recommendation against frozen evidence and a validated profile."""
        case_id, scenario = payload.get("case_id"), payload.get("scenario", "day")
        if case_id not in self.cases or scenario not in {"day", "evening", "auto"}:
            raise ValueError("Choose an available case and auto, day or evening")
        with self.lock:
            saved = list(self.state["known_edges"])
        known = self.validate_edges(payload.get("known_edges", saved))
        token = self.context_token(known, payload.get("context_token"))
        route = route_case(self.graph, self.evidence, self.cases[case_id], scenario, known, departure_at=payload.get("departure_at"))
        route["context_token"] = token
        return route

    def edge(self, key, scenario, night_factor=None, context_token=None):
        """Inspect an edge under the route's resolved context, including twilight."""
        if key not in self.graph.edges or scenario not in {"day", "evening"}:
            raise ValueError("Unknown edge or scenario")
        edge = self.graph.edges[key]
        factor = None if night_factor is None else float(night_factor)
        with self.lock:
            known = set(self.state["known_edges"])
        self.context_token(known, context_token)
        return {"edge": asdict(edge), "geometry": [self.graph.nodes[edge.u], self.graph.nodes[edge.v]],
                "evidence": self.evidence.records[key], "costs": self.evidence.breakdown(edge, scenario, known, night_factor=factor),
                "source_snapshot": self.snapshot, "osm_source_sha256": self.osm_snapshot, "source_timestamp": self.manifest["osm_source_timestamp"]}

    def update_state(self, payload, kind):
        """Atomically persist explicit familiarity or review flags, never source edits."""
        with self.lock:
            candidate = json.loads(json.dumps(self.state))
            if kind == "familiarity":
                selected = self.validate_edges(payload.get("known_edges"))
                # Knowing one physical segment applies to both walking directions.
                expanded = set(selected)
                for key in selected:
                    edge = self.graph.edges[key]
                    expanded.update(e.id for e in self.graph.physical[(edge.way_id, *sorted((edge.u, edge.v)))])
                if len(expanded) > 10_000:
                    raise ValueError("The expanded familiarity profile exceeds 10,000 edge IDs")
                candidate["known_edges"] = sorted(expanded)
            else:
                edge_id, note = payload.get("edge_id"), payload.get("note", "")
                if edge_id not in self.graph.edges or not isinstance(note, str) or not 1 <= len(note.strip()) <= 1000:
                    raise ValueError("A flag needs a current edge and a note of 1 to 1,000 characters")
                if len(candidate["flags"]) >= 1000:
                    raise ValueError("Local flag limit reached. Review the saved flags before adding more.")
                candidate["flags"].append({"edge_id": edge_id, "note": note.strip(), "created_utc": datetime.now(timezone.utc).isoformat(), "status": "unverified observation"})
            history = {**self.history, self.snapshot: candidate}
            candidate["revision"] = self.state.get("revision", 0) + 1
            save_json(self.state_path, {"version": 2, "snapshots": history})
            self.state, self.history = candidate, history
            return json.loads(json.dumps(self.state))

    def layer(self, name, bbox):
        """Return a bounded viewport subset with an explicit truncation indicator.

        The uniform index restricts exact tests to nearby buckets. The output
        cap is a rendering limit, not a claim that omitted features are absent.
        """
        if name not in {"graph", "nodes", *self.layers}:
            raise ValueError("Unknown layer")
        west, south, east, north = bbox
        center = [(west + east) / 2, (south + north) / 2]
        low, high = xy([west, south]), xy([east, north])
        radius = max(high[0] - low[0], high[1] - low[1]) / 2 + 1
        def intersects(bounds):
            """Retain geometries whose bounds touch the visible rectangle."""
            a, b, c, d = bounds
            return a <= east and c >= west and b <= north and d >= south
        features = []
        if name == "graph":
            for edge in self.graph.index.candidates(center, radius):
                points = [self.graph.nodes[edge.u], self.graph.nodes[edge.v]]
                if intersects(coordinate_bounds(points)):
                    directions = self.graph.physical[(edge.way_id, *sorted((edge.u, edge.v)))]
                    features.append({"type": "Feature", "geometry": {"type": "LineString", "coordinates": points}, "properties": {"id": edge.id, "way_id": edge.way_id, "name": edge.tags.get("name", "Unnamed " + edge.tags.get("highway", "way")), "highway": edge.tags.get("highway"), "directed_edges": [{"id": e.id, "u": e.u, "v": e.v, "length_m": e.length_m, "seconds": e.seconds} for e in directions], "derived_endpoint": edge.u.startswith("sample:") or edge.v.startswith("sample:")}})
                if len(features) > LAYER_LIMIT:
                    break
        elif name == "nodes":
            for key, point in self.node_index.candidates(center, radius):
                if west <= point[0] <= east and south <= point[1] <= north:
                    features.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": point}, "properties": {"id": key, "kind": "derived evidence-sampling point" if key.startswith("sample:") else "source OSM node"}})
                if len(features) > LAYER_LIMIT:
                    break
        else:
            for feature in self.indexes[name].candidates(center, radius):
                if intersects(coordinate_bounds(feature["geometry"]["coordinates"])):
                    features.append(feature)
                if len(features) > LAYER_LIMIT:
                    break
        return {**collection(features[:LAYER_LIMIT]), "meta": {"returned": min(len(features), LAYER_LIMIT), "truncated": len(features) > LAYER_LIMIT, "limit": LAYER_LIMIT}}


def parse_bbox(text):
    """Reject malformed, inverted or unbounded spatial requests at the API boundary."""
    try:
        bbox = [float(value) for value in text.split(",")]
    except (ValueError, AttributeError):
        raise ValueError("bbox must contain west,south,east,north") from None
    if len(bbox) != 4 or not all(math.isfinite(n) for n in bbox):
        raise ValueError("bbox must contain four finite numbers")
    west, south, east, north = bbox
    if not -71.3 <= west < east <= -70.9 or not 42.2 <= south < north <= 42.5:
        raise ValueError("bbox is outside this bounded inspector")
    return bbox


def validate_build():
    """Reject stale, partially overwritten or mixed local build products visibly."""
    marker = read_json(BUILT / "build-manifest.json")
    names = {"graph.json", "evidence.json", "cases.json", "park.json", "reports.json", "centerlines.json"}
    if set(marker.get("products", {})) != names:
        raise ValueError("Incomplete build marker. Run python -m inspector.build")
    for name, expected in marker["products"].items():
        if digest(BUILT / name) != expected:
            raise ValueError(f"Build product {name} changed or is incomplete. Rebuild before serving it.")
    if digest(ROOT / "data" / "source-manifest.json") != marker.get("public_manifest_sha256"):
        raise ValueError("Source manifest and local products disagree. Rebuild before serving them.")
    if set(marker.get("build_code", {})) != set(BUILD_CODE):
        raise ValueError("Build code receipt is missing. Rebuild before serving cached products.")
    for name, expected in marker["build_code"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("Build code changed. Rebuild before serving cached products.")


def make_handler(store):
    """Bind a prepared store without global mutable application state."""
    class Handler(BaseHTTPRequestHandler):
        """Serve the fixed local application surface with same-origin write guards."""

        def reply(self, status, body, content_type="application/json; charset=utf-8", filename=None):
            """Send length-delimited responses, conservative browser headers and no CORS."""
            if not isinstance(body, bytes):
                body = json.dumps(body, ensure_ascii=False, allow_nan=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://tile.openstreetmap.org; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
            if filename:
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.end_headers()
            self.wfile.write(body)

        def local_request(self):
            """Block DNS rebinding and foreign-origin writes to a private local service."""
            port = self.server.server_port
            allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
            host, origin = self.headers.get("Host", ""), self.headers.get("Origin")
            if host not in allowed_hosts or origin and origin not in {f"http://{item}" for item in allowed_hosts}:
                self.reply(403, {"error": "This inspector accepts local same-origin requests only"})
                return False
            return True

        def do_GET(self):
            """Serve static assets, viewport layers, evidence, source status and exports."""
            if not self.local_request():
                return
            url = urlsplit(self.path)
            query = {key: values[-1] for key, values in parse_qs(url.query, keep_blank_values=True).items()}
            try:
                if url.path in STATIC:
                    path = WEB / STATIC[url.path]
                    self.reply(200, path.read_bytes(), mimetypes.guess_type(path)[0] or "application/octet-stream")
                elif url.path == "/api/status":
                    self.reply(200, store.status())
                elif url.path.startswith("/api/layers/"):
                    self.reply(200, store.layer(url.path.rsplit("/", 1)[1], parse_bbox(query.get("bbox", "-71.135,42.345,-71.06,42.38"))))
                elif url.path == "/api/edge":
                    self.reply(200, store.edge(query.get("id"), query.get("scenario", "day"), query.get("night_factor"), query.get("context_token")))
                elif url.path == "/api/export/route.geojson":
                    route = store.route(query)
                    feature = {"type": "Feature", "geometry": {"type": "LineString", "coordinates": route["geometry"]}, "properties": {key: value for key, value in route.items() if key != "geometry"}}
                    self.reply(200, collection([feature]), "application/geo+json", "local-route.geojson")
                elif url.path == "/api/export/segments.csv":
                    route = store.route(query)
                    output = io.StringIO(newline="")
                    writer = csv.writer(output)
                    writer.writerow(["edge_id", "way_id", "name", "length_m", "walking_seconds", "historical_cost", "lighting_cost", "surface_cost", "familiarity_cost", "total_cost"])
                    for part in route["segments"]:
                        writer.writerow([safe_csv(part["base_id"]), safe_csv(part["way_id"]), safe_csv(part["name"]), part["length_m"], part["seconds"], *[part["costs"][key] for key in ("historical", "lighting", "surface", "familiarity", "total")]])
                    self.reply(200, output.getvalue().encode("utf-8-sig"), "text/csv; charset=utf-8", "local-segments.csv")
                elif url.path == "/api/export/sources.json":
                    self.reply(200, store.manifest, filename="source-manifest.json")
                elif url.path == "/api/export/layer.geojson":
                    result = store.layer(query.get("layer", "graph"), parse_bbox(query.get("bbox", "-71.135,42.345,-71.06,42.38")))
                    result["provenance"] = {"graph_revision": store.snapshot, "osm_source_sha256": store.osm_snapshot, "source_manifest": store.manifest, "scope": "bounded viewport subset, see meta.truncated"}
                    self.reply(200, result, "application/geo+json", "local-layer.geojson")
                elif url.path == "/api/export/edge.geojson":
                    result = store.edge(query.get("id"), query.get("scenario", "day"), query.get("night_factor"), query.get("context_token"))
                    feature = {"type": "Feature", "geometry": {"type": "LineString", "coordinates": result["geometry"]}, "properties": {key: value for key, value in result.items() if key != "geometry"}}
                    self.reply(200, collection([feature]), "application/geo+json", "source-edge-evidence.geojson")
                elif url.path == "/favicon.ico":
                    self.reply(204, b"", "image/x-icon")
                else:
                    self.reply(404, {"error": "No such inspector resource"})
            except (ValueError, KeyError, TypeError, OSError) as error:
                self.reply(507 if isinstance(error, OSError) else 409 if isinstance(error, (NoPath, StaleRouteContext)) else 400, {"error": str(error)})

        def do_POST(self):
            """Accept bounded JSON route queries or explicit local review-state changes."""
            if not self.local_request():
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if self.headers.get_content_type() != "application/json" or not 0 < length <= MAX_BODY:
                    self.reply(415, {"error": "A bounded application/json body is required"})
                    return
                payload = json.loads(self.rfile.read(length))
                if not isinstance(payload, dict):
                    raise ValueError("JSON body must be an object")
                if self.path == "/api/route":
                    result = store.route(payload)
                elif self.path in {"/api/familiarity", "/api/flags"}:
                    result = store.update_state(payload, self.path.rsplit("/", 1)[1])
                else:
                    self.reply(404, {"error": "No such inspector action"})
                    return
                self.reply(200, result)
            except (ValueError, KeyError, TypeError, OSError) as error:
                self.reply(507 if isinstance(error, OSError) else 409 if isinstance(error, (NoPath, StaleRouteContext)) else 400, {"error": str(error)})

        def do_OPTIONS(self):
            """Do not grant cross-origin access to local cases or review writes."""
            self.reply(403, {"error": "Cross-origin access is disabled"})

    return Handler


def main():
    """Start the already-built inspector on IPv4 loopback, never 0.0.0.0."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--state-file", type=Path, help="Separate local review-state file, for isolated browser QA")
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("port must be between 1024 and 65535")
    store = Store(args.state_file)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(store))
    print(f"Inspector ready: http://127.0.0.1:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

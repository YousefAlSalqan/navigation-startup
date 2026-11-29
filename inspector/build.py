"""Build the local inspector from cached real snapshots, never from dummy data.

Run ``python -m inspector.build`` after acquisition. Public metadata contains
source hashes and aggregate audits. Residential configuration and route results
are written only below the ignored .local directory. See docs/data-method.md.
"""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import time

from .acquire import RAW, ROOT, SOURCES, digest, save_json, verify_sources
from .daylight import parse_departure, route_daylight
from .evidence import Evidence, MODEL, collection
from .geo import contains, distance
from .graph import Edge, Graph, MAX_SEGMENT_M, NoPath

BUILT = ROOT / ".local" / "built"
AS_OF = "2026-11-28"
BUILD_CODE = ("inspector/geo.py", "inspector/graph.py", "inspector/evidence.py", "inspector/daylight.py", "inspector/build.py")
REQUIRED_SOURCES = (*SOURCES, "cambridge-crime", "dcr-lights-bounded", "osm-network")
# A public street-corner reference, not the underground Central station centroid.
CENTRAL = [-71.1038, 42.3652]
PUBS = [
    {"id": "phoenix", "name": "The Phoenix Landing", "address": "512 Massachusetts Ave", "source": "https://www.thephoenixlanding.com/"},
    {"id": "plough", "name": "The Plough and Stars", "address": "912 Massachusetts Ave", "source": "https://www.ploughandstars.com/"},
    {"id": "druid", "name": "The Druid", "address": "1357 Cambridge St", "source": "https://druidpub.com/"},
]
PARK_POLICY = {
    "osm_hours": "sunrise-sunset",
    "source": "https://esplanade.org/the-esplanade/esplanade-faqs/",
    "interpretation": "Dawn to dusk, with an exception for walk-through traffic and permitted events.",
    "evening_destination": "routing enabled for inspection at the founder's request; current park access remains unverified",
    "checked": AS_OF,
}


def read_json(path):
    """Read source and build files as UTF-8, independent of the Windows locale."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def join_rings(parts):
    """Join OSM multipolygon member ways by node identity, failing on open rings.

    Coordinate proximity cannot close a source gap. This bounded relation has a
    small member count, so a direct remaining-member scan is easier to inspect.
    """
    remaining, rings = [list(part) for part in parts], []
    while remaining:
        ring = remaining.pop(0)
        while ring[-1] != ring[0]:
            for index, part in enumerate(remaining):
                if part[0] == ring[-1] or part[-1] == ring[-1]:
                    oriented = part if part[0] == ring[-1] else list(reversed(part))
                    ring.extend(oriented[1:])
                    remaining.pop(index)
                    break
            else:
                raise ValueError("Esplanade relation has an open or missing boundary")
        rings.append(ring)
    return rings


def esplanade_geometry(osm):
    """Assemble the actual park relation, including any source inner rings."""
    nodes = {e["id"]: [e["lon"], e["lat"]] for e in osm["elements"] if e["type"] == "node"}
    ways = {e["id"]: e for e in osm["elements"] if e["type"] == "way"}
    relation = next(e for e in osm["elements"] if e["type"] == "relation" and e.get("tags", {}).get("name") == "Charles River Esplanade")
    rings = {}
    for role in ("outer", "inner"):
        members = [ways[m["ref"]]["nodes"] for m in relation["members"] if m["type"] == "way" and m["role"] == role]
        rings[role] = [[nodes[key] for key in ring] for ring in join_rings(members)]
    polygons = [[outer] for outer in rings["outer"]]
    for hole in rings["inner"]:
        parent = next((polygon for polygon in polygons if contains(hole[0], {"type": "Polygon", "coordinates": polygon})), None)
        if parent is None:
            raise ValueError("Esplanade inner ring has no containing outer ring")
        parent.append(hole)
    return {"type": "MultiPolygon", "coordinates": polygons}, relation


def resolve_address(address, features):
    """Resolve an exact normalized address to the city's primary entrance point.

    Multiple primary entrances require review rather than an arbitrary result.
    No commercial geocoder or invented location is substituted on failure.
    """
    normalize = lambda text: " ".join(text.casefold().split())
    matches = [f for f in features if normalize(f["properties"].get("Full_Addr", "")) == normalize(address) and f["properties"].get("Entry") == "Primary"]
    points = {tuple(f["geometry"]["coordinates"][:2]) for f in matches}
    if len(points) != 1:
        raise ValueError(f"Address has {len(points)} unique primary entrances. Review the source locally.")
    return list(points.pop())


def nearest_park_entry(graph, geometry):
    """Choose the closest reachable boundary entry by physical walking distance.

    Candidates are ground-path boundary entries or the ground end of a connected
    bridge/ramp inside the park. A bridge deck merely crossing the park's polygon
    is not an entrance. The straight-line lower
    bound lets us stop checking candidates once none can improve the best route.
    This is nearest within represented candidates, not a field access warranty.
    """
    inside = {key: contains(point, geometry) for key, point in graph.nodes.items()}
    candidates = {}
    def elevated(edge):
        """Identify tagged bridges without inventing a connection from their projection."""
        return edge.tags.get("bridge", "no") != "no"
    for edge in graph.edges.values():
        if edge.tags.get("highway") not in {"footway", "path", "steps", "pedestrian", "cycleway"}:
            continue
        if elevated(edge):
            continue
        node = None
        method = None
        if not inside[edge.u] and inside[edge.v]:
            node, method = edge.v, "ground path crosses the park boundary"
        elif inside[edge.u] and any(elevated(graph.edges[key]) for key in graph.adjacency[edge.u]):
            node, method = edge.u, "connected bridge/ramp meets a ground park path"
        if node is not None:
            candidates[node] = {"node_id": node, "way_id": edge.way_id, "edge_id": edge.id, "point": graph.nodes[node], "method": method}
    origin_snap = graph.snap(CENTRAL)["point"]
    ordered = sorted(candidates.values(), key=lambda item: (distance(origin_snap, item["point"]), item["node_id"]))
    checked, best = [], None
    for candidate in ordered:
        if best and distance(origin_snap, candidate["point"]) > best["walking_distance_m"]:
            break
        try:
            route = graph.route_points(CENTRAL, candidate["point"], metric="distance", target_edge_id=candidate["edge_id"])
            row = {**candidate, "walking_distance_m": route["distance_m"]}
            checked.append(row)
            if best is None or row["walking_distance_m"] < best["walking_distance_m"]:
                best = row
        except NoPath:
            checked.append({**candidate, "unreachable": True})
    if best is None:
        raise NoPath("No represented Esplanade entry is reachable")
    return best, {"candidate_count": len(candidates), "evaluated": checked, "pruned_by_geometric_lower_bound": len(candidates) - len(checked)}


def build_cases(graph, osm, addresses):
    """Create the public case and optional private case, selecting destinations first."""
    geometry, relation = esplanade_geometry(osm)
    entry, candidate_audit = nearest_park_entry(graph, geometry)
    public = {"id": "central-esplanade", "name": "Central Square to the Esplanade", "private": False,
              "origin": {"name": "Central Square public corner", "point": CENTRAL, "method": "Representative Mass Ave / Prospect area point selected by the assistant, then snapped to the graph"},
              "destination": {"name": "Nearest represented Esplanade entry", **entry, "source": f"https://www.openstreetmap.org/way/{entry['way_id']}"},
              "selection": candidate_audit, "access": PARK_POLICY}
    cases = {public["id"]: public}
    config = ROOT / ".local" / "private-cases.json"
    if config.exists():
        local = read_json(config)
        origin = resolve_address(local["origin_address"], addresses)
        candidates = []
        for pub in PUBS:
            point = resolve_address(pub["address"], addresses)
            try:
                route = graph.route_points(origin, point, metric="distance")
                candidates.append({**pub, "point": point, "walking_distance_m": route["distance_m"]})
            except NoPath:
                candidates.append({**pub, "point": point, "unreachable": True})
        reachable = [item for item in candidates if not item.get("unreachable")]
        if not reachable:
            raise NoPath("None of the verified pub candidates is reachable")
        winner = min(reachable, key=lambda item: (item["walking_distance_m"], item["id"]))
        cases["river-pub"] = {"id": "river-pub", "name": "Private River Street case to an Irish pub", "private": True,
                              "origin": {"name": local["origin_address"], "point": origin, "method": "Cambridge primary entrance address point"},
                              "destination": winner, "selection": {"method": "Minimum physical walking distance among three independently verified candidates, before applying preference costs", "exhaustive": False, "candidates": candidates}}
    park = collection([{"type": "Feature", "geometry": geometry, "properties": {"id": "esplanade", "osm_relation_id": relation["id"], "raw_tags": relation["tags"], "policy": PARK_POLICY}}])
    return cases, park


def route_case(graph, evidence, case, scenario="day", known_edges=frozenset(), verify=False, departure_at=None):
    """Return one combined route, additive evidence totals and optional search check.

    Automatic mode samples a preliminary daylight walk, then freezes its maximum
    solar night factor over the whole recommendation. If rerouting encounters a
    stronger factor, one final full-night search is conservative and terminates.
    Each A* still has static edge costs. This policy does not claim the global
    optimum of a route-dependent time-of-day objective. Manual modes remain
    reproducible overrides. Physical ETA is separate from preference cost.
    """
    if scenario not in {"day", "evening", "auto"}:
        raise ValueError("Scenario must be auto, day or evening")
    requested = scenario
    start, target = case["origin"]["point"], case["destination"]["point"]
    anchors = {"start_edge_id": case["origin"].get("edge_id"), "target_edge_id": case["destination"].get("edge_id")}
    started = time.perf_counter()
    factor = 0 if scenario in {"day", "auto"} else 1

    def calculate(value):
        """Keep one fixed nonnegative preference scalar throughout a search."""
        context = "day" if value == 0 else "evening"
        cost = lambda edge: evidence.cost(edge, context, known_edges, night_factor=value)
        return graph.route_points(start, target, "combined", cost, **anchors)

    route = calculate(factor)
    temporal = {"mode": "override", "night_factor": factor, "phase": "day" if factor == 0 else "night",
                "scope": "whole route", "search_count": 1}
    if requested == "auto":
        departure = parse_departure(departure_at)
        preview = route_daylight(route, departure)
        factor = preview["night_factor"]
        searches, fallback = 1, False
        if factor > 0:
            route = calculate(factor)
            searches += 1
        actual = route_daylight(route, departure)
        if actual["night_factor"] > factor + 1e-9:
            # Never silently underweight a slower/different walk's later darkness.
            factor, fallback = 1, True
            route = calculate(factor)
            searches += 1
            actual = route_daylight(route, departure)
        temporal = {**actual, "mode": "automatic", "sampled_night_factor": actual["night_factor"],
                    "sampled_phase": actual["phase"], "night_factor": factor,
                    "phase": "day" if factor == 0 else "night" if factor == 1 else "twilight",
                    "preview_arrival_utc": preview["arrival_utc"], "preview_night_factor": preview["night_factor"],
                    "conservative_full_night_fallback": fallback, "search_count": searches}
    elif departure_at is not None:
        # A provided timestamp must still be valid, even in a manual override.
        parse_departure(departure_at)
    scenario = "day" if factor == 0 else "evening"
    cost = lambda edge: evidence.cost(edge, scenario, known_edges, night_factor=factor)
    route["search_ms"] = round((time.perf_counter() - started) * 1000, 2)
    totals = defaultdict(float)
    coverage = defaultdict(float)
    segment_rows = []
    for part in route["parts"]:
        base = graph.edges[part["base_id"]]
        edge = Edge(part["id"], base.u, base.v, base.way_id, part["length_m"], part["seconds"], base.tags, base.id)
        breakdown, record = evidence.breakdown(edge, scenario, known_edges, night_factor=factor), evidence.records[base.id]
        for key, value in breakdown.items():
            if key != "factors":
                totals[key] += value
        length = part["length_m"]
        coverage["crime_area_m"] += length if record["historical"]["area"] else 0
        coverage["light_within_40m_m"] += length if record["lighting"]["nearest_m"] is not None and record["lighting"]["nearest_m"] <= 40 else 0
        coverage["surface_tag_m"] += length if record["surface"]["osm_surface"] != "unknown" else 0
        coverage["explicit_pedestrian_m"] += length if record["topology"]["kind"] == "explicit pedestrian way" else 0
        segment_rows.append({**part, "name": base.tags.get("name", "Unnamed " + base.tags.get("highway", "way")), "way_id": base.way_id, "costs": breakdown})
    route.update({"case_id": case["id"], "scenario": scenario, "requested_scenario": requested, "temporal": temporal,
                  "totals": dict(totals), "coverage": dict(coverage), "segments": segment_rows,
                  "familiarity_active": bool(known_edges), "known_edge_count": len(known_edges), "model": MODEL,
                  "notice": "Experimental evidence-weighted walking preference. Not a safety prediction. Endpoint snap approaches and current conditions need field verification."})
    if verify:
        check = graph.route_points(start, target, "combined", cost, use_heuristic=False, **anchors)
        if abs(check["cost"] - route["cost"]) > 1e-6:
            raise AssertionError("A* and Dijkstra disagree on the optimal cost")
        fastest = graph.route_points(start, target, "time", **anchors)
        route["verification"] = {"dijkstra_cost": check["cost"], "cost_difference": check["cost"] - route["cost"], "dijkstra_expanded": check["expanded_nodes"], "time_only_seconds": fastest["seconds"], "extra_physical_seconds": route["seconds"] - fastest["seconds"]}
    return route


def source_manifest(osm, evidence, graph):
    """Publish hashes and source limitations, excluding local paths and private trips."""
    reference_path = RAW / "cambridge-source-manifest.json"
    reference = {row["id"]: row for row in read_json(reference_path)["datasets"]} if reference_path.exists() else {}
    receipts = verify_sources(REQUIRED_SOURCES)
    sources = []
    for name in SOURCES:
        path = RAW / f"{name}.geojson"
        prior = reference.get(name, {})
        receipt = receipts[name]
        sources.append({**receipt, "feature_count": receipt["record_count"], "license": "PDDL-1.0",
                        "limitations": prior.get("limitations", "Inventory geometry does not establish current physical condition or access.")})
    for name, license_text, limitation in [
        ("cambridge-crime", "Cambridge open data terms", f"Report dates, area centroids and 100-block descriptions. No exact incident coordinates or exposure denominator. Latest report: {evidence.audit['crime_latest_report']}."),
        ("dcr-lights-bounded", "Reuse rights unresolved. Raw data remains local.", f"{receipts['dcr-lights-bounded']['record_count']} inventory records. IDs checked against the bounded query at acceptance. Operation and illumination unknown."),
        ("osm-network", "ODbL-1.0", "Bounded extract. Missing references at the clip boundary stay disconnected. Pedestrian rules are an explicitly limited subset."),
    ]:
        sources.append({**receipts[name], "license": license_text, "limitations": limitation})
    return {"built_utc": datetime.now(timezone.utc).isoformat(), "as_of": AS_OF, "osm_source_timestamp": osm["source_timestamp"], "osm_pbf_sha256": osm["pbf_sha256"], "osm_parser_version": osm["parser_version"], "bbox": osm["bbox"], "sources": sources, "graph_audit": graph.audit, "evidence_audit": evidence.audit, "model": MODEL, "park_policy": PARK_POLICY}


def main():
    """Build cached graph/evidence/cases and reproducible case-level verification."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebuild-graph", action="store_true")
    args = parser.parse_args()
    BUILT.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    verify_sources(REQUIRED_SOURCES)
    osm = read_json(RAW / "osm-network.json")
    graph_path = BUILT / "graph.json"
    input_hash = digest(RAW / "osm-network.json")
    cached = read_json(graph_path) if graph_path.exists() else None
    import_code = {name: digest(ROOT / name) for name in ("inspector/graph.py", "inspector/geo.py")}
    reusable = (cached and not args.rebuild_graph
                and cached["audit"].get("osm_input_sha256") == input_hash
                and cached["audit"].get("import_code_sha256") == import_code
                and cached["audit"].get("max_sampling_segment_m") == MAX_SEGMENT_M)
    graph = Graph.from_dict(cached) if reusable else Graph.from_osm(osm)
    graph.audit["osm_input_sha256"] = input_hash
    graph.audit["import_code_sha256"] = import_code
    save_json(graph_path, graph.to_dict())
    sources = {name: read_json(RAW / f"{name}.geojson") for name in SOURCES}
    sources["dcr-lights-bounded"] = read_json(RAW / "dcr-lights-bounded.geojson")
    evidence = Evidence(sources, read_json(RAW / "cambridge-crime.json"), AS_OF)
    evidence.attach(graph.edges, graph.nodes)
    save_json(BUILT / "evidence.json", evidence.to_dict())
    save_json(BUILT / "centerlines.json", sources["sidewalk-centerlines"])
    print(json.dumps({"graph": graph.audit, "evidence": evidence.audit}), flush=True)
    cases, park = build_cases(graph, osm, sources["address-points"]["features"])
    save_json(BUILT / "cases.json", cases)
    save_json(BUILT / "park.json", park)
    reports = {}
    for case_id, case in cases.items():
        reports[case_id] = {}
        for scenario in ("day", "evening"):
            try:
                reports[case_id][scenario] = route_case(graph, evidence, case, scenario, verify=True)
            except NoPath as error:
                reports[case_id][scenario] = {"held": str(error)}
        print(json.dumps({"case": case_id, "destination": case["destination"]["name"], "day_distance_m": reports[case_id]["day"].get("distance_m"), "evening_held": "held" in reports[case_id]["evening"]}), flush=True)
    save_json(BUILT / "reports.json", reports)
    manifest = source_manifest(osm, evidence, graph)
    (ROOT / "data").mkdir(exist_ok=True)
    save_json(ROOT / "data" / "source-manifest.json", manifest, indent=2)
    # This local completion marker detects an interrupted/mixed build at startup.
    # Hashes of residential case products are intentionally not published.
    products = {name: digest(BUILT / name) for name in ("graph.json", "evidence.json", "cases.json", "park.json", "reports.json", "centerlines.json")}
    save_json(BUILT / "build-manifest.json", {"products": products, "public_manifest_sha256": digest(ROOT / "data" / "source-manifest.json"), "build_code": {name: digest(ROOT / name) for name in BUILD_CODE}})
    print(json.dumps({"build_seconds": round(time.perf_counter() - started, 2), "case_count": len(cases)}), flush=True)


if __name__ == "__main__":
    main()

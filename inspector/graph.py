"""Directed walking topology, immutable query overlays, A* and Dijkstra.

This bounded prototype is deliberately not a complete worldwide OSM router.
Access decisions and omissions are audited. Only shared OSM node identities
connect ways. Parallel edges preserve their IDs. Preferences do not alter ETA.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
import heapq
import math

from .geo import SpatialIndex, distance, project_segment

WALK_MPS = 1.4
HEURISTIC_MAX_MPS = 2.0
MAX_SEGMENT_M = 20
PEDESTRIAN = {"footway", "pedestrian", "path", "steps", "living_street"}
SHARED = {"residential", "unclassified", "service", "tertiary", "tertiary_link", "secondary", "secondary_link", "primary", "primary_link", "road"}
DENIED = {"no", "private", "use_sidepath", "permit", "destination", "customers", "employees", "delivery", "agricultural", "forestry", "restricted", "emergency"}
FOOT_ALLOWED = {"yes", "designated", "permissive", "official"}


def pedestrian_restriction(tags):
    """Apply foot-specific precedence at both nodes and ways without credentials."""
    foot, access = tags.get("foot", ""), tags.get("access", "")
    if foot in DENIED or access in DENIED and foot not in FOOT_ALLOWED:
        return "pedestrian_access"
    if any(tags.get(key) for key in ("access:conditional", "foot:conditional")) or tags.get("opening_hours", "24/7") not in {"", "24/7"}:
        return "conditional_access_not_evaluated"
    return None


class NoPath(ValueError):
    """The represented permitted graph has no route between the requested states."""


@dataclass(frozen=True)
class Edge:
    """One directed physical segment, possibly a request-local partial segment."""
    id: str
    u: str
    v: str
    way_id: str
    length_m: float
    seconds: float
    tags: dict
    base_id: str = ""

    @property
    def source_id(self):
        """Return the stable-in-this-snapshot edge used for evidence and familiarity."""
        return self.base_id or self.id


def access_reason(tags):
    """Return an exclusion reason or None for this documented pedestrian subset."""
    highway, foot, access = tags.get("highway", ""), tags.get("foot", ""), tags.get("access", "")
    explicit_foot = foot in FOOT_ALLOWED
    if tags.get("area") == "yes":
        return "area_not_linear_topology"
    if highway not in PEDESTRIAN | SHARED and not (highway == "cycleway" and explicit_foot):
        return "unsupported_highway"
    restriction = pedestrian_restriction(tags)
    if restriction:
        return restriction
    if highway in SHARED and tags.get("sidewalk") == "separate":
        return "separately_mapped_sidewalk_required"
    if tags.get("construction") not in {None, "no"}:
        return "construction"
    return None


class Graph:
    """Shared graph with adjacency lists; a query adds only its two snap overlays."""

    def __init__(self, nodes, edges, audit=None):
        """Build adjacency and a local physical-segment snap index once."""
        self.nodes, self.edges, self.audit = nodes, edges, audit or {}
        self.adjacency = defaultdict(list)
        self.physical = defaultdict(list)
        for edge in edges.values():
            self.adjacency[edge.u].append(edge.id)
            self.physical[(edge.way_id, *sorted((edge.u, edge.v)))].append(edge)
        physical_edges = [min(group, key=lambda e: e.id) for group in self.physical.values()]
        self.index = SpatialIndex(physical_edges, lambda e: (
            min(nodes[e.u][0], nodes[e.v][0]), min(nodes[e.u][1], nodes[e.v][1]),
            max(nodes[e.u][0], nodes[e.v][0]), max(nodes[e.u][1], nodes[e.v][1])))

    @classmethod
    def from_osm(cls, data):
        """Create directed segments from actual OSM nodes and accepted ways."""
        all_nodes = {str(e["id"]): [e["lon"], e["lat"]] for e in data["elements"] if e["type"] == "node"}
        blocked = {str(e["id"]) for e in data["elements"] if e["type"] == "node" and pedestrian_restriction(e.get("tags", {}))}
        foot_restricted = {str(member["ref"]) for e in data["elements"] if e["type"] == "relation" and e.get("tags", {}).get("restriction:foot") for member in e.get("members", []) if member["type"] == "way"}
        source_node_count = len(all_nodes)
        edges, used, excluded = {}, set(), Counter()
        for way in sorted((e for e in data["elements"] if e["type"] == "way"), key=lambda e: e["id"]):
            tags, way_id = way.get("tags", {}), str(way["id"])
            reason = "foot_turn_restriction_conservative" if way_id in foot_restricted else access_reason(tags)
            if reason:
                excluded[reason] += 1
                continue
            direction = tags.get("oneway:foot", "no")
            for u, v in zip(way["nodes"], way["nodes"][1:]):
                u, v = str(u), str(v)
                if u not in all_nodes or v not in all_nodes or u in blocked or v in blocked or u == v:
                    excluded["missing_or_blocked_segment"] += 1
                    continue
                length = distance(all_nodes[u], all_nodes[v])
                if length <= 0:
                    continue
                # Derived points subdivide source geometry for evidence sampling.
                # IDs include the source way/pair, so crossing ways never connect.
                divisions = math.ceil(length / MAX_SEGMENT_M)
                chain = [u]
                for index in range(1, divisions):
                    key = f"sample:{way_id}:{u}:{v}:{index}:{divisions}"
                    all_nodes[key] = [all_nodes[u][axis] + index / divisions * (all_nodes[v][axis] - all_nodes[u][axis]) for axis in (0, 1)]
                    chain.append(key)
                chain.append(v)
                for left, right in zip(chain, chain[1:]):
                    part_length = distance(all_nodes[left], all_nodes[right])
                    seconds = part_length / (0.7 if tags.get("highway") == "steps" else WALK_MPS)
                    pairs = [(right, left)] if direction in {"-1", "reverse"} else [(left, right)] if direction in {"yes", "1", "true"} else [(left, right), (right, left)]
                    for a, b in pairs:
                        key = f"{way_id}:{a}>{b}"
                        edges[key] = Edge(key, a, b, way_id, part_length, seconds, tags)
                used.update(chain)
        return cls({key: all_nodes[key] for key in used}, edges, {"excluded": dict(excluded), "source_nodes": source_node_count, "nodes": len(used), "derived_sampling_nodes": sum(key.startswith("sample:") for key in used), "max_sampling_segment_m": MAX_SEGMENT_M, "directed_edges": len(edges)})

    def to_dict(self):
        """Serialize compact graph data without repeating a way's tag map per edge."""
        return {"nodes": self.nodes, "ways": {e.way_id: e.tags for e in self.edges.values()}, "edges": [[e.id, e.u, e.v, e.way_id, e.length_m, e.seconds] for e in self.edges.values()], "audit": self.audit}

    @classmethod
    def from_dict(cls, data):
        """Restore a validated cached graph produced by to_dict."""
        return cls(data["nodes"], {row[0]: Edge(*row, data["ways"][row[3]]) for row in data["edges"]}, data.get("audit"))

    def snap(self, point, max_distance_m=80, edge_id=None):
        """Match a permitted segment, optionally anchored to an identified source edge.

        A known entrance must not jump to another level at the same coordinate.
        An unanchored address match still needs physical connector verification.
        """
        if len(point) != 2 or not all(isinstance(n, (int, float)) and math.isfinite(n) for n in point):
            raise ValueError("A coordinate must contain two finite numbers")
        choices = []
        if edge_id is not None and edge_id not in self.edges:
            raise ValueError("Endpoint anchor is not in this graph")
        candidates = [self.edges[edge_id]] if edge_id else self.index.candidates(point, max_distance_m)
        for edge in candidates:
            fraction, location, gap = project_segment(point, self.nodes[edge.u], self.nodes[edge.v])
            if gap <= max_distance_m:
                choices.append((gap, edge.seconds / edge.length_m, edge.id, fraction, location))
        if not choices:
            raise NoPath("No supported walking segment within the endpoint snap limit")
        gap, _, key, fraction, location = min(choices)
        return {"edge_id": key, "fraction": fraction, "point": location, "distance_m": gap}

    def route(self, start, target, metric="time", cost_fn=None, use_heuristic=True):
        """Find a node-to-node route, retaining ordered edge IDs and physical ETA."""
        return self._search(start, target, metric, cost_fn, use_heuristic, {}, {}, {}, set())

    def route_points(self, start, target, metric="time", cost_fn=None, use_heuristic=True, start_edge_id=None, target_edge_id=None):
        """Route between projected edge positions without mutating shared topology."""
        snaps = [self.snap(start, edge_id=start_edge_id), self.snap(target, edge_id=target_edge_id)]
        cuts, nodes, overlay_edges, adjacency, masked = defaultdict(list), {}, {}, defaultdict(list), set()
        endpoint_ids = []
        for index, snap in enumerate(snaps):
            base = self.edges[snap["edge_id"]]
            canonical = tuple(sorted((base.u, base.v)))
            fraction = snap["fraction"] if base.u == canonical[0] else 1 - snap["fraction"]
            if fraction <= 1e-10:
                endpoint_ids.append(canonical[0])
            elif fraction >= 1 - 1e-10:
                endpoint_ids.append(canonical[1])
            else:
                node_id = f"@{index}"
                previous = next((entry for entry in cuts[(base.way_id, *canonical)] if abs(entry[0] - fraction) < 1e-10), None)
                if previous:
                    node_id = previous[1]
                else:
                    cuts[(base.way_id, *canonical)].append((fraction, node_id))
                    nodes[node_id] = snap["point"]
                endpoint_ids.append(node_id)
        for physical_key, entries in cuts.items():
            for base in self.physical[physical_key]:
                masked.add(base.id)
                oriented = [(fraction if base.u == physical_key[1] else 1 - fraction, node) for fraction, node in entries]
                positions = [(0, base.u), *sorted(oriented), (1, base.v)]
                for index, ((left, u), (right, v)) in enumerate(zip(positions, positions[1:])):
                    key = f"{base.id}~{index}"
                    part = Edge(key, u, v, base.way_id, base.length_m * (right - left), base.seconds * (right - left), base.tags, base.id)
                    overlay_edges[key] = part
                    adjacency[u].append(key)
        result = self._search(*endpoint_ids, metric, cost_fn, use_heuristic, nodes, overlay_edges, adjacency, masked)
        result["snaps"] = snaps
        return result

    def _search(self, start, target, metric, cost_fn, use_heuristic, extra_nodes, extra_edges, extra_adjacency, masked):
        """A* core; h=0 executes the independent Dijkstra priority rule."""
        if metric not in {"time", "distance", "combined"} or (metric == "combined" and cost_fn is None):
            raise ValueError("Unsupported route metric")
        def position(key):
            """Read a virtual position before the shared graph coordinate."""
            return extra_nodes[key] if key in extra_nodes else self.nodes[key]
        if start not in self.nodes and start not in extra_nodes or target not in self.nodes and target not in extra_nodes:
            raise NoPath("Endpoint is outside the supported graph")
        def estimate(node):
            """Use the proven geometric floor, never guessed future penalties."""
            return (distance(position(node), position(target)) / (1 if metric == "distance" else HEURISTIC_MAX_MPS)) if use_heuristic else 0
        best, previous = {start: 0.0}, {}
        queue, expanded = [(estimate(start), 0.0, start)], 0
        while queue:
            _, cost, node = heapq.heappop(queue)
            if cost > best[node] + 1e-9:
                continue
            expanded += 1
            if node == target:
                break
            keys = [key for key in self.adjacency.get(node, ()) if key not in masked] + list(extra_adjacency.get(node, ()))
            for key in keys:
                edge = extra_edges[key] if key in extra_edges else self.edges[key]
                weight = cost_fn(edge) if metric == "combined" else edge.length_m if metric == "distance" else edge.seconds
                floor = edge.length_m if metric == "distance" else edge.seconds
                if not math.isfinite(weight) or weight < floor - 1e-8:
                    raise ValueError("Edge cost violates the finite nonnegative travel-time floor")
                candidate = cost + weight
                if candidate < best.get(edge.v, math.inf) - 1e-9:
                    best[edge.v], previous[edge.v] = candidate, edge
                    heapq.heappush(queue, (candidate + estimate(edge.v), candidate, edge.v))
        else:
            raise NoPath("No permitted connection exists in this source graph")
        path, node = [], target
        while node != start:
            edge = previous[node]
            path.append(edge)
            node = edge.u
        path.reverse()
        geometry = [position(start)] + [position(edge.v) for edge in path]
        return {"edge_ids": [e.id for e in path], "base_edge_ids": [e.source_id for e in path], "distance_m": sum(e.length_m for e in path), "seconds": sum(e.seconds for e in path), "cost": best[target], "expanded_nodes": expanded, "geometry": geometry, "parts": [{"id": e.id, "base_id": e.source_id, "length_m": e.length_m, "seconds": e.seconds} for e in path]}

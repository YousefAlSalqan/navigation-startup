# Routing algorithm exploration

November 28, 2026. This is a focused algorithm note, before a full product specification. It proposes an approach and identifies correctness conditions. No application implementation, graph import or routing benchmark has started.

## 1. Recommendation and algorithm choice

**Use A* for a walking trip with one origin and destination, on a shared pedestrian graph with costs frozen for that query. Keep Dijkstra as the correctness reference.** The choice is conditional on preserving a valid lower-bound heuristic. A* does not make the underlying safety evidence accurate. It minimizes the configured cost on the represented graph.

Dijkstra expands using accumulated cost g. A* prioritizes g+h, where h estimates remaining cost. With h=0, the priority rule becomes Dijkstra's. A useful lower bound can reduce exploration toward the destination, but A* is not always faster and has no automatic improvement in worst-case complexity. If most of the cost comes from uncertain penalties that the heuristic ignores, its guidance can be weak.

For a static state graph with V states, E transitions, constant-time edge evaluation, a consistent heuristic and an indexed binary heap:

| Option | Worst-case search time | Search memory beyond graph | Preparation and tradeoff |
|---|---|---|---|
| Dijkstra | O((V+E) log V) | O(V) | No geometric heuristic. Simple reference for each objective. Useful for one-to-many calculations. |
| A* | O((V+E) log V) | O(V) | Low-cost geometric estimate. Often explores fewer states in point-to-point searches, with no measured speedup claimed here. |
| Bidirectional A* | Same broad worst-case class | O(V) across both searches | Worth using through a tested engine for static queries. Reverse costs and stopping conditions must be correct. First frontier contact is not sufficient in general. |
| Landmark-assisted A* | Depends on explored state count, same broad worst-case class | Search plus landmark tables | Preprocessing and storage may yield a stronger lower bound. Reuse requires metric/topology compatibility. |

The stored adjacency graph itself takes O(V+E), plus geometry and attribute storage. A lazy priority queue can retain O(E) entries, unlike an indexed heap. Turn-state expansion changes V and E, so bounds must refer to the actual search states. Actual graph size, latency and memory remain unknown because no graph has been imported.

Contraction hierarchies can be very effective for prepared metrics, but arbitrary request-specific weights complicate compatibility. This is a reason to start with a flexible mode, not a claim that all hierarchy methods forbid customization. The earlier inspection found that GraphHopper11.1 rejects request custom models in its CH mode. [Pinned router source](https://github.com/graphhopper/graphhopper/blob/11.1/core/src/main/java/com/graphhopper/routing/Router.java)

### Heuristic and cost floor

Use a two-dimensional geometric distance metric and define:

`h(n) = geometric_distance(n, destination) / vmax`

The maximum speed must bound every permitted traversal in the selected graph. An average walking speed is not a valid maximum. Adding ferries or faster modes changes this requirement. Zero-horizontal-distance vertical links do not create horizontal progress in this heuristic.

Require every edge's generalized cost to be at least its physical travel time, and its physical time to be at least endpoint geometric distance divided by vmax. For edge u to v, the triangle inequality then gives:

`h(u) <= distance(u,v)/vmax + h(v) <= travel_time(u,v) + h(v) <= cost(u,v) + h(v)`

This is a consistency proof for the proposed mathematical model, not a result from a routing test. Ignoring unknown future penalties keeps the estimate optimistic. Inventing a future crime or familiarity penalty inside h could overestimate it.

Positive costs alone do not establish this particular bound. A familiarity reward can leave a cost positive while dropping it below the assumed travel-time floor. Prefer a nonnegative unfamiliarity penalty. If an engine already discounts some edges below physical time, its lower bound must account for those discounts.

Official A* documentation warns about overestimating heuristics. Valhalla's pinned pedestrian implementation explicitly adjusts its heuristic factor for cost preferences and minimum linear factors, illustrating why changing weights requires attention to the bound. [NetworkX A*](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.shortest_paths.astar.astar_path.html), [Valhalla3.9.3 pedestrian source](https://github.com/valhalla/valhalla/blob/3.9.3/src/sif/pedestriancost.cc)

## 2. The graph I would use

Use a **directed pedestrian multigraph**. Nodes are meaningful connection or decision points. Edges are actual traversable walking segments. Parallel edges preserve different choices such as a ramp and stairs between the same places. Direction captures pedestrian-specific restrictions and asymmetric traversal conditions, rather than copying every vehicle one-way rule.

| Object | Proposed contents |
|---|---|
| Node | ID, coordinate, level/elevation context, junction/crossing/entrance role. |
| Directed edge | Edge ID, from/to IDs, shape, length, physical traversal time and pedestrian access. |
| Physical attributes | Sidewalk side, crossing, steps/ramp, width/slope/surface where supported, plus known access restrictions. |
| Evidence attributes | Historical incident intensity, lighting/condition observations, confidence, source, observation date and evidence version. |
| Personal overlay | Familiarity for supported directed segments or matched corridors, without editing shared evidence. |

Use OSM topology and pedestrian tags as the base. Separate sidewalks and explicit crossing links matter because opposite sides of the same road can differ. Some OSM areas describe sidewalks only through road tags. That can support a coarse representation but cannot establish the exact side, crossing continuity or current condition. [OSM pedestrian mapping guidelines](https://wiki.openstreetmap.org/wiki/Guidelines_for_pedestrian_navigation)

This small diagram illustrates connectivity, not a real Boston street:

```mermaid
flowchart LR
    A[North sidewalk A] <-->|Walking segment| B[North sidewalk B]
    C[South sidewalk A] <-->|Walking segment| D[South sidewalk B]
    B <-->|Supported crossing| D
```

Do not connect opposite sidewalks at every nearby coordinate. A bridge and a road crossing in the map image are not automatically connected. Steps, ramps, levels, barriers and entrances must retain their topology. Sidewalk polygons provide evidence and shape, but do not by themselves form a connected routing graph.

Keep curved geometry separately from connection nodes. Split at real junctions and meaningful attribute boundaries, or preserve piecewise attributes for accurate partial-edge costs. A crime point or lamp is an observation to associate with walking edges, not a new walkable connection.

Origin and destination need to be matched to plausible permitted edges. Introduce temporary start/end positions when they lie partway along an edge, and charge only the traversed portion. Nearest geometric proximity alone can snap across a wall, waterway or inaccessible entrance. Retain ambiguity rather than fabricating a connector.

Use adjacency lists or the engine's compact tiled representation, with a spatial index for location matching and evidence joins. Persist graph/evidence versions. IDs may change after rebuilds, so saved familiarity needs stable source references plus versioned geometry matching rather than a bare engine edge ID. A bounded pilot graph must include appropriate connecting paths. Cropping away a possible detour changes the optimization domain and must be explicit.

All travelers share topology and common evidence. Each request reads a cost view with its own weights and matched familiarity. It need not copy or rebuild the city graph. Freeze that view for the search. Return ordered directed edge IDs as well as geometry, because node IDs alone cannot identify which parallel ramp or stair edge was chosen.

If a future cost depends on the incoming direction, such as a turn penalty, search state must include incoming-edge context. One label per physical junction is then insufficient even for static costs. The initial model can avoid that extra context where all costs are represented by explicit traversed edges.

## 3. Costs and multiple route candidates

For edge e, traveler u and a frozen query context q, a proposed cost is:

`cost(e,u,q) = tau(e) * [1 + a*H(e,q) + b*L(e,q) + c*S(e,q) + d*U(e,u)]`

- tau is estimated physical traversal time, including supported delays.
- H is the selected historical incident-pattern intensity.
- L is the lighting penalty, with a supported daytime/nighttime policy.
- S is the street/crossing-condition penalty.
- U is unfamiliarity. Known corridors reduce U toward zero.

Coefficients and feature values must be finite and nonnegative. Normalize and bound features before they reach the search. Unknown data requires an explicit policy and confidence flag, rather than silently becoming a zero-danger score. This formula is a design option, not a calibrated safety model.

The physical ETA remains the sum of tau, independently of preference penalties. Increasing a crime or unfamiliarity penalty must not claim that someone physically walks more slowly. GraphHopper's documented distinction between speed and priority is a useful example of this separation. [GraphHopper11.1 custom models](https://github.com/graphhopper/graphhopper/blob/11.1/docs/core/custom-models.md)

Feature integration must be consistent over time or distance so subdividing one street does not change its score. Fixed charges belong to real events, such as a crossing, rather than every stored shape vertex. If attributes vary along an edge, partial traversal needs the corresponding partial cost.

Use declared familiar streets or corridors first. Time in the city can influence a weak preference prior, but does not establish knowledge of each street. When there is no local familiarity evidence, leave that component inactive rather than assigning invented distinctions. Adding the same unfamiliarity multiplier everywhere can merely increase the relative preference for short trips.

### Query sequence

1. Choose immutable graph, evidence, access and personal-profile versions for the query. Exclude confirmed prohibited, closed or impassable paths and enforce required access constraints.
2. Match the endpoints to permitted graph positions. Calculate the fastest valid walking candidate using physical time.
3. Search with a few objective settings: fastest, balanced physical/history evidence, and a stronger supported familiarity preference. Change costs before the searches.
4. Calculate separate time, length and evidence explanations. Deduplicate by actual segment/geometry overlap and apply the stated detour policy.
5. Return one to three meaningful valid candidates, including fewer when no distinct acceptable alternative exists.

An excluded path must be unavailable to the search. A very large penalty alone still allows it when no cheaper connection exists.

Three independent objectives imply about three search workloads, plus endpoint matching, overlay lookup and result comparison. They can produce identical routes. Displaying three cards is not itself an algorithmic requirement when the topology supplies only one useful corridor.

Yen's k-shortest loopless paths is an optional later candidate generator, not the first requirement. Low cost order does not guarantee geographic diversity. NetworkX's specific Yen-based function excludes MultiDiGraph, so parallel ramp/stair/sidewalk edges cannot be silently collapsed to use it. Its documented implementation complexity must not be generalized to every Yen implementation. [Yen-based function](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.simple_paths.shortest_simple_paths.html)

### A hard detour cap is a separate constraint

Candidates from A* under different edge-cost settings, followed by a walking-time filter, are practical, but do not prove the best feasible route under an independent hard cap was found. A lower-scoring candidate might be over the cap, while an undiscovered acceptable candidate exists. The bounded-candidate approach can return the fastest valid route or fewer alternatives honestly.

An exact minimum-score route subject to a walking-time budget is a resource-constrained problem and can require multiple labels or a different formulation. The general problem is harder than ordinary single-weight shortest path. Do not set a composite-cost A* cutoff to fastest_minutes+5 and assume it enforces physical minutes. [Hassin's restricted shortest-path paper](https://pubsonline.informs.org/doi/10.1287/moor.17.1.36)

### Start with frozen time conditions

For the first algorithm experiment, hold day/night penalties and access information fixed throughout a query. Scheduled paths still need to be valid over the supported planned trip window. Conservatively excluding a path that may close during that window can reject feasible early traversals, which limits coverage but avoids pretending a current-open check covers arrival.

True arrival-time-dependent conditions require a different state/label design. A path can arrive at a junction at minute5 with preference cost10, while another arrives at minute8 with cost8. If the next gate closes at minute6, retaining only the cheapest partial route loses the valid continuation. Physical FIFO travel behavior does not solve the additional-cost issue.

Keep elapsed time distinct from generalized preference cost. Full timed preferences may need multiple labels, waiting rules and carefully justified dominance, or a time-expanded approximation. A* remains useful as the search framework, but an ordinary one-label-per-node implementation is not sufficient by itself. [Batz and Sanders primary publication](https://publikationen.bibliothek.kit.edu/1000097637)

## 4. Data, integration and performance constraints

The current [historical audit](historical-crime-routing-proposal.md) found 294,250 plausibly geolocated records in 2023-2026. The current [street-data audit](boston-street-data-audit.md) found material limits:

| Constraint | Algorithm consequence |
|---|---|
| Latest geolocated incident October28, newest records lack points | H is a dated historical layer. Missing new incidents cannot mean lower risk. Generic categories lack verified outdoor context and pedestrian exposure. |
| Newer lighting inventory has zero populated inspection dates and four lumen values | Fixture proximity cannot stand for verified illumination. Use confidence, recent reported outages and checked corridors. |
| Sidewalk/ramp observations mostly date to 2019-2024 | Treat them as dated observations. Recent reports supplement them without establishing complete current coverage. |
| Walking topology and source-to-sidewalk matching are unverified | A* cannot repair missing crossings, incorrect levels, unknown access or wrong-side evidence joins. Field checks and topology validation are required. |
| Richer GIS reuse terms and time semantics remain unresolved | Resolve chosen source rights and occurrence-time interpretation before relying on them in the product. |

Geographic storage precision is not surveyed accuracy. Use appropriate metre-based distance calculations for local spatial joins rather than raw longitude/latitude differences. There is no calibrated crime-to-pedestrian-harm probability or validated familiarity adjustment in the inspected data. Profile-dependent cost is a preference, while measured evidence remains shared.

Prepare common source-to-edge associations outside route requests using a spatial index, followed by exact candidate checks. For N source records and M physical edges, comparing every pair costs O(N*M) before geometry work. An index reduces typical candidate work, but dense clusters and overlapping geometries can still be expensive. Candidate count and geometry complexity must be measured. Avoid remote API/database calls for every expanded edge. Common attributes and matched personal edge IDs should support local constant-time lookup where feasible.

GraphHopper flexible mode and Valhalla remain the engine candidates. Valhalla already uses A* variants, including bidirectional search for static routes, and separates edge/transition costing from search. Reuse an engine's importer, access handling and path reconstruction where the required cost contract can be demonstrated. Map our conceptual cost into the engine explicitly and check any existing discounts, hierarchy pruning, snapping and special-mode behavior. [Valhalla Thor](https://valhalla.github.io/valhalla/contributing/architecture/thor/), [Valhalla Sif](https://valhalla.github.io/valhalla/contributing/architecture/sif/)

The earlier Valhalla demo inspection demonstrated a synthetic street-factor route change, but did not validate our combined formula or optimality. It also observed one result when departure-time awareness was enabled. Several objective searches are a candidate approach to alternatives, not a verified solution to timed access. A hosted API exposing only a few fastest routes cannot substitute for controlling search costs.

### First checks after implementation is authorized

Compare A* and Dijkstra on identical frozen graphs and objective settings. Require equal optimal cost within justified numerical tolerance, allowing different tied paths. Verify access exclusions, parallel edges, partial-edge costs, segmentation invariance, disconnected components, profile isolation and heuristic lower bounds. Add timed-state or hard-budget tests only if those contracts are selected.

Measure endpoint matching, overlay preparation, states expanded, search time, geometry reconstruction and memory separately, then measure total request work. Include longer detours, sparse connections, water barriers, dense junctions, unavailable paths and several concurrent profiles. No latency target, speedup or scalability result has been measured in this research. All existing project artifacts remain research documents.

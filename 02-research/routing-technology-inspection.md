# Routing technology inspection

Inspection date: November 28, 2026.

**OpenStreetMap supports the proposed flexibility. It supplies map data. The important restrictions come from the routing engine, its operating mode, and the API provider.** Valhalla and GraphHopper in an appropriate flexible configuration are the current shortlist.

This inspection combines official documentation, selected release-pinned source files, and three synthetic requests to the public Valhalla demo. No product implementation, installation, deployment, paid API connection, or account configuration was performed.

## 1 Requirements

The founder has made safety-aware route generation, a distinct interface, and user-dependent street preferences core requirements. A person may have spent little time in a city, know certain areas well, or repeatedly use particular streets. Those differences should affect route calculation.

| Requirement | What counts as support |
| --- | --- |
| Multiple walking routes | Generate useful candidates with different objectives or geometry, subject to detour and overlap limits. |
| Personal street costs | A profile changes costs while searching the graph, rather than only reordering a fixed list afterward. |
| Environmental and night preferences | Use the chosen evidence and time context, with explicit handling of unknown data. |
| Stable access constraints | Familiarity cannot override prohibited access, known closures, or required accessibility. |
| Independent users | One profile cannot modify the shared public map or another user's route. |

Reported-crime inclusion remains undecided. Familiarity, time in a city, and a composite route cost are not validated probabilities of harm.

## 2 Separate the layers

| Layer | Role | Relevant restriction |
| --- | --- | --- |
| OpenStreetMap data | Street topology and tagged attributes | Tags can be incomplete. License and attribution obligations apply. The data does not impose one routing objective. |
| Routing engine and service | Search the graph with selected costs and constraints | Determines request-level flexibility. A hosted service can expose less than its underlying engine. |
| Renderer and location search | Draw routes and resolve destinations | A renderer does not decide street costs. Tile, search, and display terms are separate choices. |

OSM's main API is a map editing service, not a complete navigation backend. Use an appropriate extract or provider with a routing engine. Public tiles are a separate best-effort service without guaranteed production capacity. MapLibre can render the application's route geometry without selecting the route. [OSM API policy](https://operations.osmfoundation.org/policies/api/), [tile policy](https://operations.osmfoundation.org/policies/tiles/), [OSM license](https://www.openstreetmap.org/copyright), [MapLibre map API](https://maplibre.org/maplibre-gl-js/docs/API/classes/Map/).

## 3 Main routing options

| Technology | Multiple routes | Personal street weighting | Restriction and assessment |
| --- | --- | --- | --- |
| Google Routes API | Documents up to three alternatives in addition to the default. None with intermediate waypoints. | No documented arbitrary street-cost input or familiarity overlay. | We can evaluate returned candidates, but our preferred route may never be among them. Cannot be the sole personalized engine. |
| Mapbox Directions API | Its documented alternatives option lists driving, driving-traffic, and cycling, excluding walking. | Walking exposes a walkway bias, not our arbitrary per-street model. | The hosted Directions interface does not meet the complete walking requirement. |
| Valhalla 3.9.3 | Alternatives for eligible static two-location requests. | Request-specific factors on matched street geometry through `linear_cost_factors`. | Alternatives exclude time-dependent and multipoint requests. Strong candidate with a material feature-combination limit. |
| GraphHopper 11.1 in flexible mode | Documents alternative-route count, overlap, and weight controls. | Request custom models adjust priorities and geographic areas. Custom attributes require import or extension. | CH speed mode rejects request custom models. Landmark use has compatibility restrictions. Strong other candidate, subject to configuration and combined tests. |
| openrouteservice | Hosted restrictions list three alternatives and a 100 km limit for alternative and round-trip routes. | Engine custom models are experimental and unavailable on its public API. | Self-hosting needs the relevant graph-build option. Secondary option rather than a direct hosted solution. |

Sources: [Google alternatives](https://developers.google.com/maps/documentation/routes/alternative-routes), [Google request fields](https://developers.google.com/maps/documentation/routes/reference/rest/v2/TopLevel/computeRoutes), [Google modifiers](https://developers.google.com/maps/documentation/routes/reference/rest/v2/RouteModifiers), [Mapbox Directions](https://docs.mapbox.com/api/navigation/directions/), [Valhalla pinned API](https://github.com/valhalla/valhalla/blob/3.9.3/docs/docs/api/route/api-reference.md), [GraphHopper custom models](https://github.com/graphhopper/graphhopper/blob/11.1/docs/core/custom-models.md), [GraphHopper API](https://github.com/graphhopper/graphhopper/blob/11.1/docs/web/api-doc.md), [openrouteservice custom models](https://github.com/GIScience/openrouteservice/blob/v10.1.1/docs/api-reference/endpoints/directions/custom-models.md), [hosted limits](https://giscience.github.io/openrouteservice/hosted-api-restrictions).

### Google

Reordering Google's returned routes is a narrower capability than generating routes under our objective. Forcing intermediate waypoints can shape a journey, but disables the documented alternatives feature. It does not provide general street-level cost control.

The reviewed Routes policy also requires results displayed on a map to use a Google map and restricts caching. Billing-region and service-specific terms need review before combining Google results with another map or building persistent derived records. No specific customer contract was inspected. [Routes policy](https://developers.google.com/maps/documentation/routes/policies).

### GraphHopper

The 11.1 router explicitly rejects `custom_model` in CH speed mode. Its landmark path invokes a compatibility check. These are source-level restrictions, not just documentation caveats. [Pinned router source](https://github.com/graphhopper/graphhopper/blob/11.1/core/src/main/java/com/graphhopper/routing/Router.java).

Area rules could express declared familiar zones. Exact street matching and new lighting evidence require an attribute strategy or extension. A broad polygon can affect unintended neighboring streets. Change preference priority without fabricating walking speed, so the time estimate remains meaningful. Hosted custom-profile geographic coverage depends on plan. [Hosted documentation](https://docs.graphhopper.com/openapi).

### OSRM

OSRM can return alternatives, but its HTTP profile is determined by the Lua profile used in data extraction. The ordinary endpoint does not expose our arbitrary per-user street overlay. More extensive customization is possible, but would add work before proving the product. This is a poor default for the current requirement, rather than an OSM-data limitation. [Pinned HTTP API](https://github.com/Project-OSRM/osrm-backend/blob/v26.11.0/docs/http.md), [profile preparation](https://github.com/Project-OSRM/osrm-backend/blob/v26.11.0/docs/profiles.md).

## 4 Running-service observations

Official documentation identifies a public Valhalla demo for fair-use exploration. Its status endpoint reported **3.9.3-4d8b206**. Three low-volume research requests used synthetic central Boston coordinates. This was not a published app or production deployment. [Demo documentation](https://valhalla.github.io/valhalla/start/introduction/), [status endpoint](https://valhalla1.openstreetmap.de/status).

Start: `(42.3565, -71.0623)`. Destination: `(42.3499, -71.0780)`. All requests used pedestrian costing, kilometers, and requested two alternatives.

| Request | Changed input | Routes observed | Primary distance | Observation |
| --- | --- | ---: | ---: | --- |
| Baseline | None | 3 | 1.563 km | Three distinct encoded geometries returned. |
| Synthetic profile | Factor 5 on the baseline route geometry through `linear_cost_factors` | 3 | 1.700 km | Primary geometry changed while alternatives remained available. |
| Departure-time-aware profile | Same overlay, plus `date_time` with `type=0` | 1 | 1.700 km | Documented time-dependent alternatives restriction appeared. |

The changed primary had an approximately 118-second longer service estimate and 8.77% more distance. Factor 5 was arbitrary and chosen to expose behavior. It was not a fitted familiarity weight or a safety model.

Distinct geometries do not establish useful diversity, acceptable overlap, physical correctness, or reduced harm. The demo graph and binary can change. No repeatability, load, battery, or hardware benchmark was performed.

One profile alternate had a lower reported `summary.cost` than the primary. This remains unresolved. Ordering and cost semantics must be inspected before assuming the first result is best under every displayed metric. These queries do not prove global optimality.

Raw requests and responses were retained locally. This report contains synthetic parameters and observations, without any private user's location or profile.

## 5 How familiarity should affect routing

Keep common street evidence separate from the personal familiarity model. Knowing a street does not improve its lighting, reduce traffic, or change access rules. Familiarity can contribute to a personalized cost while measured attributes remain intact.

A proposed conceptual cost is:

`travel time + environmental penalty + unfamiliarity penalty`

Penalties should accumulate with traversed distance or time. A constant charge per stored edge would make subdividing the same street change its score. Context can increase the unfamiliarity contribution after dark or when the person explicitly requests conservative guidance. These interactions need testing.

| Profile signal | Useful role | Limit |
| --- | --- | --- |
| Time since arrival | A weak initial preference or onboarding suggestion | Long residence does not establish familiarity with every area. |
| User-marked familiar areas | Direct input available on the first day | A region can include streets the person does not know. |
| Saved or familiar routes | More specific recurring-corridor information | Parallel streets are not automatically familiar. |
| Repeated consented traversals | Possible later evidence of street familiarity | Requires matching, decay, privacy controls, and uncertainty handling. |

Declared familiar areas and saved corridors are a more inspectable starting point than continuous background tracking. A person could know the accommodation-to-campus route and prefer clearer main streets elsewhere.

Prepare one shared city graph and common environmental evidence. Construct a bounded personal overlay for the request, then search. Do not rebuild or mutate the public map for each user. Valhalla's matched line factors and GraphHopper's geographic priority rules are candidate mechanisms. The application still has to supply the meaning and evidence behind those inputs.

Do not use access-override fields to represent familiarity. Valhalla's separate beta `allow_types` option can override access and is inappropriate for this purpose. Keep required closures and access checks independent of profile preferences.

## 6 Multiple routes and time semantics

Multiple routes can mean different objectives, such as fastest, environmental preference, and familiarity preference. It can also mean different geometries under one objective. These are distinct operations and can return the same path.

Generate a bounded candidate set, compute consistent explanation metrics, remove duplicates, and apply explicit detour and overlap policies. Show fewer candidates when the graph offers fewer acceptable routes. A bridge or limited entrance can make alternatives impossible regardless of provider.

Several objective calls may help when an alternatives endpoint is limited. They do not guarantee diversity or solve arrival-time restrictions automatically. Repeating the same objective can produce the same path. Mandatory access rules must survive candidate generation and filtering.

Computing darkness once before a request and applying a fixed night overlay is different from evaluating time-dependent costs and access at estimated arrival at every edge. The latter matters for dusk, park closing times, and scheduled transit. Valhalla's built-in alternatives cannot be assumed to cover it. We observed one result when departure-time awareness was added.

The MVP must choose and disclose its time behavior. We cannot silently disable access or departure-time rules to produce more route cards. A later design may generate candidates under several objectives and validate arrival-time constraints, but that needs its own correctness argument and tests.

## 7 Algorithm and operational limits

Use costs valid for the search algorithm. Nonnegative additions above a known baseline are easier to reason about than rewards below a precomputed lower bound. A reward that invalidates a heuristic can produce an incorrect result. GraphHopper's landmark checks are a concrete example. Flexible Dijkstra/A* can provide a correctness reference before speedups.

Let R be the number of profile searches and S the work of one eligible search. Multiple objectives cost approximately R times the search work, plus overlay preparation and result processing. A standard static Dijkstra reference with a decrease-key heap has O((V + E) log V) time and O(V) search state, beyond the stored graph. This does not predict latency or cover time-dependent multimodal state.

Overlay construction needs a budget too. Sending a city-sized collection of line factors on every request could be expensive. Precompute shared attributes, use a bounded personal overlay or suitable server extension, and avoid a remote lookup for every edge explored.

Graph edge IDs can change after a map rebuild. Familiarity records need a versioned matching strategy using appropriate source references and geometry. An OSM way ID alone is not always a complete directed segment identity. Unmatched or new edges remain unknown.

Shared caches must include all route-affecting context: the relevant profile or derived overlay, graph version, time policy, and constraints. Cross-user cache contamination can produce the wrong route and disclose preferences.

The workstation is Windows. Valhalla's overview notes incomplete Windows support. If selected, inspect a supported runtime or hosting option before assuming a native Windows development setup. Nothing was installed here. [Valhalla overview](https://github.com/valhalla/valhalla).

## 8 Recommendation and selection gate

**Retain OSM. Evaluate Valhalla first for request-specific street geometry costs, with GraphHopper flexible mode as the other serious candidate.** The live observations strengthen Valhalla's feasibility, but its alternatives/time combination and reported-cost ordering need resolution before selection.

Use a replaceable renderer such as MapLibre and choose tile and search services separately. A map renderer does not have to determine the routing engine. Check the chosen services' terms together before mixing their content. No provider has been selected or paid.

The open design choices are how familiarity is declared, acceptable extra travel, time semantics, and reported-crime inclusion. Before selecting a production deployment, verify these combinations:

1. Different synthetic profiles change relevant street costs and route selection without rebuilding the graph.
2. Candidates respect required access and time rules and use understood ranking metrics.
3. Multiple walking results have useful diversity when possible, with detour limits and duplicate removal.
4. Profile A cannot affect profile B through shared state or caches.
5. Data updates, overlay size, latency, memory, and maintenance fit measured budgets.

The three demo requests establish only part of this gate. No Boston safety model, familiarity model, production backend, or interface was built.

## 9 Version and evidence record

| Component | Inspected release | Release date | Selected pinned file SHA |
| --- | --- | --- | --- |
| Valhalla | 3.9.3 | Nov 17, 2026 | API: `c650890a40e56165a647ac79d44609e876ff56ac` |
| GraphHopper | 11.1 | Sep 29, 2026 | Custom models: `d623bd188833f17ee86b984760c11a71a2c8f6a4`. Router: `2622bcede5bfc71e580d9111d11449c8531d5c7c` |
| openrouteservice | v10.1.1 | Nov 18, 2026 | Custom models: `fc3f2da1690469c6de4ca46db5b5a9abc64ebf36` |
| OSRM | v26.11.0 | Nov 1, 2026 | HTTP API: `88bb700efe229c57e6be771e25ad232c29a1705f` |

Release records: [Valhalla](https://github.com/valhalla/valhalla/releases/tag/3.9.3), [GraphHopper](https://github.com/graphhopper/graphhopper/releases/tag/11.1), [openrouteservice](https://github.com/GIScience/openrouteservice/releases/tag/v10.1.1), [OSRM](https://github.com/Project-OSRM/osrm-backend/releases/tag/v26.11.0).

Some documentation landing pages describe development versions. The openrouteservice landing page displayed a snapshot, while GraphHopper's development docs included parameter features not assumed to exist in 11.1. Release-pinned files control the source-level conclusions above. Hosted APIs and the public demo remain separate deployments.

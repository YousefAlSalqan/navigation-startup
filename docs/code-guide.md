# Code guide

This is a bounded, local research inspector. It builds one combined walking recommendation per selected case. The routing objective, source limitations and engineering provenance are part of its output. There is no hosted backend, database, account system, production deployment or calibrated pedestrian risk model.

The [decision register](engineering-decisions.md) separates founder requirements from assistant choices, including dated amendments after independent review and the whole-route twilight clarification. The [data method](data-method.md) documents the actual evidence. The [first case](cases/01-central-esplanade.md) records the reproducible public journey and discovered corrections.

## Data flow and ownership

```mermaid
flowchart LR
  Sources[Official source downloads and OSM PBF] --> Raw[Ignored local snapshots]
  Raw --> Graph[Directed graph and sampling points]
  Raw --> Evidence[Area history and physical evidence]
  Graph --> Build[Local build and hash completion marker]
  Evidence --> Build
  Build --> Server[Loopback Python service]
  Profile[Separate local familiarity and flags] --> Server
  Server --> UI[Leaflet inspection workbench]
  Server --> Exports[Local GeoJSON and CSV exports]
```

The source graph and prepared evidence are shared read-only during requests. Endpoint projections create request-local graph overlays. Familiarity and flags have their own locked local state. No request changes a source snapshot. Browser QA uses a different state file.

## Python modules and functions

Every module, class and function has an in-source docstring. The tables below explain its role in the complete flow. Units are metres, physical seconds and explicitly labeled seconds-equivalent preference costs. Geometry is longitude/latitude WGS84, while Leaflet expects latitude/longitude when constructing map points.

| Module | Functions and classes | Responsibility and contract |
| --- | --- | --- |
| `inspector/__init__.py` | Package documentation | Defines the prototype boundary. Importing it does not acquire data or start a service. |
| `inspector/geo.py` | `distance`, `xy`, `project_segment` | Haversine physical distance, fixed local metric coordinates for indexing/area, and clamped projection to a source line. Projection reports an unmodeled approach gap. |
| `inspector/geo.py` | `coordinate_bounds`, nested `visit` | Traverse coordinate arrays and reject empty geometry. Bounds support spatial candidate filtering. |
| `inspector/geo.py` | `ring_contains`, `contains`, `area_m2`, nested `ring_area` | Boundary-inclusive point-in-polygon tests, polygon holes and approximate local area. These are geometry operations, not permission checks. |
| `inspector/geo.py` | `SpatialIndex.__init__`, `candidates` | Uniform bounding-box buckets followed by exact caller predicates. Candidate IDs are deduplicated. Oversized extents fail visibly. |
| `inspector/acquire.py` | `digest`, `save_json` | Chunked SHA-256 and atomic compact UTF-8 JSON replacement. Temporary files are local. |
| `inspector/acquire.py` | `download`, `get_json` | Cached/atomic downloads and bounded API reads. Failed, empty or malformed JSON refreshes cannot replace the prior valid source file. |
| `inspector/acquire.py` | `validate_features`, nested `valid_coordinates`, `validate_crime`, `load_osmium`, `validate_pbf` | Validate structured nonempty geometry and finite WGS84 positions, crime schema/count/cap, and all PBF buffers before cache promotion. The PBF parser's C++ filter avoids per-object Python callbacks during validation. |
| `inspector/acquire.py` | `acquisition_records`, `cached_receipt`, `record_source`, `acquire_source`, `verify_sources` | Record accepted URL/query/time/hash/count, preserve original provenance on reuse, explicitly adopt reviewed legacy caches, and reject modified/unreceipted inputs before building. |
| `inspector/acquire.py` | `acquire_dcr` | Bounded object-ID query, ID-anchored pages, explicit output CRS and unique/count checks. Transfer-limit flags cause failure. |
| `inspector/acquire.py` | `extract_osm`, nested `Clip` handlers | Import-only pyosmium PBF stream. Retain bounded node coordinates/tags, source ways, pub POIs and relevant relations. Missing outside references stay disconnected. Record PBF digest, timestamp and parser version. |
| `inspector/acquire.py` | `main` | Explicit acquisition CLI. Reuse sources unless `--refresh` is supplied. Guard the crime response limit rather than silently truncating. |
| `inspector/graph.py` | `NoPath`, `Edge`, `Edge.source_id` | Explicit no-route error and immutable directed segment. Partial edges refer back to their evidence/familiarity base ID. Parallel source ways retain distinct identities. |
| `inspector/graph.py` | `pedestrian_restriction`, `access_reason`, `Graph.from_osm` | Apply consistent node/way foot precedence. Exclude permit/destination/customer/employee and unsupported timed restrictions. Roads tagged `sidewalk=separate` require mapped pedestrian ways, while mapped crossings remain available. Preserve direction and geometry sampling without coordinate-based joins. |
| `inspector/graph.py` | `Graph.__init__`, `to_dict`, `from_dict` | Prepare adjacency, physical reverse-edge groups and snap index. Serialize tags once per source way. |
| `inspector/graph.py` | `snap`, `route`, `route_points` | Match permitted geometry, optionally honor an identified entrance edge, and create partial-edge overlays for one query. No overlay is added to the shared graph. |
| `inspector/graph.py` | `_search`, nested `position`, `estimate` | Binary-heap A*. With zero heuristic it uses Dijkstra's priority rule. Retain ordered edge IDs and physical geometry, validate the time floor, and fail on disconnected endpoints. |
| `inspector/evidence.py` | `collection`, `area_code` | GeoJSON wrapper and normalized source area identifiers. |
| `inspector/evidence.py` | `Evidence.__init__` | Filter declared crime categories/date window, deduplicate report/category rows, aggregate to authoritative areas, and index inventories. Reject unmatched selected area codes and audit excluded non-area sidewalk geometries. |
| `inspector/evidence.py` | `attach` | Match each physical segment midpoint to actual area geometry, nearest fixture and containing sidewalk polygon. Reuse the same evidence for reverse directions. Surface values are explicit OSM cues, while current condition remains unknown. |
| `inspector/evidence.py` | `breakdown`, `cost` | Add the declared terms to physical time for one frozen scenario and known-edge set. Familiarity cannot rewrite source history or reduce the physical floor. |
| `inspector/daylight.py` | `_utc_instant`, `parse_departure` | Normalize strict calendar ISO/datetime instants to UTC. Reject malformed offsets before Python can normalize them. Apply the 1900–2100 range to departures, allowing their derived walk to cross New Year. Omitted automatic departure uses UTC now. |
| `inspector/daylight.py` | `solar_elevation` | Compute geometric solar-centre elevation from actual longitude/latitude and Julian centuries using NOAA/Meeus equations. Validate finite coordinate bounds and keep the apparent-sunset correction separate. |
| `inspector/daylight.py` | `route_daylight` | Accumulate physical part times along route vertices, calculate the maximum twilight/night factor, and retain departure/arrival, first exposure sample and maximum sampling interval. One factor applies to the whole route. |
| `inspector/evidence.py` | `to_dict`, `from_dict` | Store each physical evidence record once with edge references, then restore those references for serving. |
| `inspector/build.py` | `read_json`, `join_rings`, `esplanade_geometry` | Read UTF-8 and assemble the actual park multipolygon by member node identity. Missing/open boundaries or orphan holes fail. |
| `inspector/build.py` | `resolve_address` | Exact normalized city primary-entrance address match. Ambiguous or absent entrances require review. |
| `inspector/build.py` | `nearest_park_entry`, nested `elevated` | Find ground-path boundary entries and connected bridge/ramp ground ends. Select minimum represented walking distance before applying preferences. Use straight-line lower bounds to prune impossible improvements. Anchor the selected entrance to its source edge. |
| `inspector/build.py` | `build_cases` | Prepare the public case and optional local residential case. Select the pub by physical walking distance among three verified candidates. The list is explicitly non-exhaustive. |
| `inspector/build.py` | `route_case`, nested `calculate` | Return one combined route for auto/day/evening. Automatic mode predicts the day walk, freezes its maximum solar factor, and recalculates if needed. A later/darker changed walk triggers one conservative full-night search. Return resolved timing, partial costs, coverage and optional fixed-objective A*/Dijkstra diagnostics. Published access uncertainty remains informational. |
| `inspector/build.py` | `source_manifest`, `main` | Publish sanitized provenance and aggregate audits. Reuse graph cache only for matching OSM input hash/sampling limit. Build reports and write a final local completion marker covering every product. |
| `inspector/server.py` | `safe_csv`, `parse_bbox`, `validate_build` | Escape spreadsheet triggers, bound spatial requests, and reject mixed/incomplete build products by hash. |
| `inspector/server.py` | `Store.__init__`, `status`, `validate_edges` | Load verified products, prepare display indexes, expose local catalog/state, and validate profile IDs against the current snapshot. |
| `inspector/server.py` | `StaleRouteContext`, `Store.context_token` | Bind accepted source/model semantics and the actual known-edge set to one consistency token. Changed source or familiarity rejects stale downloads/inspection with HTTP409. Notes alone do not invalidate it. The token is not authentication. |
| `inspector/server.py` | `Store.route`, `edge` | Validate case/scenario and calculate a recommendation, or return a complete sampled source edge and raw associated evidence. Route partial-edge costs are retained in the route response. |
| `inspector/server.py` | `Store.update_state` | Save explicit familiarity or a bounded note by graph revision. Retain read-only prior snapshots. Persist before committing in-memory state, then advance the revision. Locking protects the transaction. |
| `inspector/server.py` | `Store.layer`, nested `intersects` | Use spatial candidates and exact bounding-box filtering. Return up to 12,000 viewport features with a visible truncation indicator. Display omission is never interpreted as source absence. |
| `inspector/server.py` | `make_handler`, nested `Handler` methods | Bind one store, serve only allowlisted static files/API routes, validate Host/Origin, require bounded JSON writes, and set browser security headers without granting CORS. GET handles local exports. OPTIONS refuses cross-origin use. |
| `inspector/server.py` | `main` | Bind `127.0.0.1`, run the local development service and close it on interruption. `--state-file` supports isolated QA. |

## Search model and bounds

For a sampled edge with physical time `t`, the cost is:

```text
t × (1 + 0.40 H (1 + N) + 0.15 L N + 0.25 S + 0.20 F)
```

The four source/preference factors and solar factor `N` are bounded from zero to one. Day sets `N=0`, with exactly zero lighting contribution. Full night sets `N=1`, doubling historical preference. Twilight interpolates. Each search receives one immutable factor. Empty familiarity is inactive. The physical walking estimate remains separate from this preference objective. It omits signal delays, stops, weather, crowding and individual speed calibration.

The seconds heuristic is straight-line Haversine distance divided by 2 metres/second. Actual modeled speeds are at most 1.4 metres/second, and every objective edge cost is at least physical time. The triangle inequality therefore supplies a lower bound. Distance searches use straight-line distance. Invalid discounts, negative/nonfinite weights and disconnected routes fail explicitly.

This implementation uses a lazy binary heap. Worst-case search work is `O((V + E) log E)` and auxiliary search storage is `O(V + E)`. This is not an indexed decrease-key heap. The query overlay adds only endpoint splits. Automatic mode uses at most three sequential A* searches and linear work in their returned route vertices for solar sampling. The constant search bound preserves those asymptotic bounds. Solar sampling retains a compact context rather than a time-expanded graph. Verification adds a Dijkstra and time-only diagnostic, outside normal query counts. Geometry/evidence construction and browser output costs are additional to search work.

Evidence matching costs the candidate features returned by the spatial buckets plus their exact geometry tests. Dense overlapping geometry can still be expensive. Park entry preparation scans the graph and tests containment. Its small member-ring join uses direct scans because this source relation has only 18 outer member ways. Candidate route searches stop once the remaining geometric lower bounds exceed the best distance. No logarithmic worst-case claim is made for the uniform spatial index.

The Dijkstra check shares the relaxation/path reconstruction core with A*. It independently changes the priority rule, so parity tests heuristic behavior, not the truth of the source data or every possible common-code defect. Small fixture tests also assert concrete direction, selected way, source gap and partial-length behavior.

## Browser and launcher

`web/index.html` defines semantic controls, a map region, a source dialog and an evidence panel. `web/styles.css` owns the two-column desktop layout, stacked 375px touch layout, keyboard focus, contrast and reduced-motion rules. Leaflet is pinned locally with its upstream license and hashes in `web/vendor/leaflet/PROVENANCE.md`. Vendor code stays unmodified.

`web/app.js` functions are grouped by their observable responsibility:

| Functions | Responsibility |
| --- | --- |
| `scenario`, `element`, `api`, `status`, `mapNotice`, `acceptReview` | Read controls, create safe text nodes, call same-origin JSON and expose errors. Ignore stale local-state responses. Source values never enter `innerHTML`. |
| `localDepartureValue`, `departureInstant`, `updateDepartureControls` | Manage the native local datetime input, reject DST-skipped times, convert to an explicit UTC instant and disable departure input for manual test overrides. Display the browser timezone and actual selected UTC offset. |
| `edgeQuery`, `downloadRoute` | Pin inspection/downloads to the displayed route's consistency token and exact night factor. Fetch route/CSV downloads before creating local Blob links so stale-context errors are shown as a recalculate message. |
| `applyBasemapPolicy`, `updateLayerExport` | Disable external tiles before private viewport changes unless explicitly enabled. Maintain a bounded, provenance-bearing graph/evidence layer export for the current view. |
| `fitRoute`, `calculate`, `drawRoute`, `showSummary` | Fetch one recommendation, discard stale route responses, draw exact edge geometry and approach gaps, and expose separate costs/coverage/exports. |
| `evidenceBlock`, `inspectEdge`, `closeInspector` | Show exact source/partial route evidence and invalidate delayed responses on selection, close or recalculation. A flag confirmation belongs to the submitted edge, even if selection changes before the response. |
| `updateFamiliarButton`, `toggleFamiliar` | Reflect and change explicit local familiarity, then recalculate against unchanged source evidence. |
| `layerStyle`, `renderLayer`, `loadLayers` | Render real source geometry, safe popups, viewport limits and stale-response protection. Raster tiles are only a basemap. Routing and evidence remain local if tiles fail. |
| `showSources`, `initialize` | Present source hashes/rights/assumptions, wire controls and start with the public case, an explicit browser-local departure and automatic solar timing. |

`run-inspector.ps1` starts the service using an explicit interpreter, a real installed Python, or the app's bundled interpreter. It does not install packages, acquire data, open firewall rules or start a cloud service.

## HTTP contract

All API responses are JSON except the explicit CSV/GeoJSON exports. Errors are `{ "error": "description" }`. Invalid inputs return 400. Unavailable permitted paths and stale supplied route contexts return 409. Disallowed Host/Origin return 403, missing resources return 404 and local persistence failure returns 507. Writes require `application/json` and a body from 1 to 1,000,000 bytes. No credentials or arbitrary path arguments are accepted by the API.

| Method and path | Inputs | Output or effect |
| --- | --- | --- |
| GET `/api/status` | None | Local cases, sanitized source manifest, current state/revision and read-only prior snapshot observations. Private data remains on this loopback service. |
| GET `/api/layers/<name>` | `bbox=west,south,east,north` | GeoJSON FeatureCollection plus `{returned,truncated,limit}` metadata. Names: graph, nodes, crime, lights, sidewalks, centerlines, park. Bounds stay in the documented local region. |
| GET `/api/edge` | `id`, resolved `scenario`, optional `night_factor`, `context_token` | Full sampled edge and costs at that factor. Invalid/nonfinite/empty factors fail. Supplied stale context returns409. |
| POST `/api/route` | `case_id`, `scenario=auto/day/evening`, optional `known_edges`, `departure_at`, `context_token` | One recommendation plus resolved timing and a source/familiarity consistency token. ISO departure requires Z or valid +/-HH:MM. Automatic omission uses UTC now. Explicit blanks fail. Omitted scenario remains day for compatibility. |
| POST `/api/familiarity` | `known_edges` | Replace local familiarity with validated current IDs. Expand physical reverse directions. Maximum 10,000 resulting IDs. Empty clears it. |
| POST `/api/flags` | `edge_id`, `note` | Append an unverified local observation. Notes have 1–1,000 nonblank characters. Maximum 1,000 local flags. Flags do not silently change routing. |
| GET `/api/export/route.geojson` | `case_id`, `scenario`, optional `departure_at`, `context_token` | Route with temporal provenance. Browser exports pin departure and profile/source token. Changed context returns409 and asks for recalculation. Private exports contain residential geometry. |
| GET `/api/export/segments.csv` | `case_id`, `scenario`, optional `departure_at`, `context_token` | Matching per-part costs under the same token gate. Source text is escaped against spreadsheet formula triggers. |
| GET `/api/export/sources.json` | None | Sanitized public source manifest. No raw incident rows or residential configuration. |
| GET `/api/export/layer.geojson` | `layer`, `bbox` | Bounded viewport geometry, IDs, directed edge records, source provenance and explicit truncation metadata. Not a claim that the capped subset is complete. |
| GET `/api/export/edge.geojson` | `id`, resolved `scenario`, optional `night_factor`, `context_token` | Full sampled source geometry/evidence with matched factor/profile and stale-context rejection. |

This service is development tooling. It is not hardened for Internet exposure. There are no raw-data filesystem routes. Public basemaps contact the external tile service. Private views use local graph/evidence by default, with explicit optional tile opt-in. Local OSM attribution stays visible. No tile prefetching or offline tile scraping is implemented.

## Tests and known boundaries

`tests/test_graph.py` checks access/direction, parallel identity, A*/Dijkstra parity, time floors, partial-edge overlays, sampling and grade-separated endpoint anchors. `test_evidence.py` checks area aggregation, unknowns, serialization and familiarity isolation. `test_build.py` checks source ring/address failures and park access/entrance semantics. `test_acquire.py` checks cache preservation after bad refreshes. `test_server.py` sends real HTTP requests to an isolated fixture service and checks privacy, exports, validation and state isolation.

`tests/browser-qa.cjs` launches a separate actual-data service/state file, exercises both cases, source layers, segment evidence, familiarity, flags and exports, then checks desktop, mobile and tile failure. It writes local screenshots and a JSON report, closes the browser, and removes only its own temporary review state. The normal profile is untouched.

Source completeness outside the bounding region, current field access, functioning lamps, current sidewalk defects, historical boundary consistency, category calibration, customer demand and any reduction in harm are unverified. There is no open-space triangulated navigation mesh. Map polygons and nodes are inspection layers, not invented walkable connections. Full route alternatives, mobility profiles and live closure integration remain outside this first build.

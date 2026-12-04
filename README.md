# Navigation: local evidence inspector

Walking through a new city can feel confusing, even with a map.<br>
This research explores a guide that could consider which streets you know and what they're like to walk on.<br>
One idea is to show an unfamiliar shortcut next to a route that follows streets you already know.

This project examines a Boston navigation startup based on *A Conversational, Objective-Switchable Navigation System*, white paper v0.2, dated August 15, 2026.

**Working scope: one combined walking recommendation, a real OSM graph, historical reported crime, fixture inventory, surface cues and explicit local familiarity.** This is a local research workbench. It does not predict harm or guarantee a safe route.

The founder approved implementation on November 28, 2026 after the source research and visual-inspection proposal. The [decision register](docs/engineering-decisions.md) records their actual requirements separately from assistant choices. Earlier research remains available as dated context.

## Open the existing local build

From this checkout in PowerShell:

```powershell
.\run-inspector.ps1
```

Open **http://127.0.0.1:8765** in your browser. The launcher can use the Codex app's bundled Python on this machine. On another machine, pass an explicit Python 3.12+ executable:

```powershell
.\run-inspector.ps1 -Python 'C:\Path\To\Python312\python.exe'
```

The service binds only to loopback. Stop a foreground run with Ctrl+C. There is no cloud deployment or API key. The server uses Python's standard library. Leaflet 1.9.4 renders the map. Public basemap tiles require Internet access. Private journeys use local graph/evidence by default, with explicit optional external-tile opt-in. Attribution remains visible with tiles off.

If the service is already running, open the URL instead of starting another copy. The background run started for this inspection records its process ID in `.local/server.pid` and output in `.local/server.stdout.log` / `.local/server.stderr.log`. These local operational files are ignored by Git.

## Inspect the first journeys

1. Choose **Central Square to the Esplanade**, automatic timing and your departure time. A wholly daylight walk has zero lighting cost. If it reaches twilight, the strongest predicted influence applies to every segment. **Day test** and **Night test** retain explicit comparison overrides.
2. Toggle graph, nodes/sampling points, reporting areas, fixtures and sidewalk layers. Click a route or graph segment, or use the keyboard segment list.
3. Review source IDs, dates, raw attributes, unknowns and component costs. Mark a known segment familiar or save a local observation. Neither rewrites source evidence.
4. Export route GeoJSON, per-part CSV, a bounded graph/source layer, selected-edge evidence or the source manifest. Layer exports retain direction/IDs and report truncation. Residential exports and screenshots may reveal the local origin. Keep them local.

The second case uses the founder's privately configured Cambridge River Street origin. It selects **The Plough and Stars** by minimum walking distance among three verified pub candidates, before applying preferences. That list is not exhaustive. Residential configuration, derived routes and saved profile are ignored by Git.

The [first-case report](docs/cases/01-central-esplanade.md) records **2.033 km / 24.2 minutes** for the day route, source identities, entrance selection, components and corrected mistakes. The founder removed the blanket evening hold. Both scenarios now calculate an inspection route. Published park hours and the walk-through exception remain informational, with current access unverified.

## Build from a fresh checkout

Use Python 3.12+ and enough local space for the Massachusetts PBF and products. The initial PBF was approximately 312 MB. Startup does not acquire data.

```powershell
python -m pip install --target .local/python-tools -r requirements-data.txt
python -m inspector.acquire
python -m inspector.build
python -m inspector.server
```

If the `python` alias is unavailable, substitute an absolute interpreter path. Acquisition accepts `--pbf 'C:\Path\massachusetts.osm.pbf'` to reuse a real PBF. Keep exact raw files to reproduce their hashes. A later moving `latest` download is a refresh, not exact reproduction.

Accepted snapshots are reused by default. Source receipts preserve query, timestamp, hash and count. `python -m inspector.acquire --refresh` fetches new sources explicitly. Staged schema/count/ID/PBF checks run before promotion. Rebuild afterward. Import/geometry code hashes invalidate stale graph caches. Startup rejects mixed products or changed build logic. Reviewed legacy snapshots require explicit `--adopt-cache`, with unknown transport dates labeled honestly.

For a local residential case, create `.local/private-cases.json` with your own address:

```json
{ "origin_address": "YOUR CAMBRIDGE ADDRESS" }
```

The builder requires one exact normalized primary-entrance match in official address data. Ambiguous/missing matches fail for review. Without that file, the public case still builds. Never commit residential configuration or private products. Review flags survive graph refreshes as read-only prior snapshots in **Sources & method**. New graphs start with inactive familiarity.

## Engineering record

| Read | Contents |
| --- | --- |
| [Decisions](docs/engineering-decisions.md) | Founder requirements, assistant choices, assumptions and trade-offs. |
| [Code guide and API](docs/code-guide.md) | Every module/function group, ownership, algorithm bounds, browser behavior and HTTP failure paths. |
| [Data method](docs/data-method.md) | Sources, area aggregation, lighting/surface limits, coefficients, licensing and reproduction. |
| [First public case](docs/cases/01-central-esplanade.md) | Actual input, endpoint, selection, measured output, corrections and field-check priorities. |
| [Second route test](docs/cases/02-route-sensitivity.md) | Actual day/evening path change, public geometry, component costs, rejected sidewalk-only candidate and ranking limits. |
| [Trip-aware twilight](docs/trip-daylight.md) | Location/date/time-based solar context, whole-route influence, proposed night crime multiplier, conservative rerouting and timezone behavior. |
| [Why the Central route stays the same](docs/cases/04-central-calculation-explained.md) | Actual displayed inputs, component arithmetic, time-only/detour comparisons, lighting-floor limits and the linear-interpolation explanation. |
| [Three condition comparisons](docs/cases/05-three-condition-comparison.md) | Crime-driven and lighting-driven street changes, a fragile near tie, and a combined-condition border example exposing missing crime coverage. |
| [Development ledger](docs/development-log.md) | Detailed checkpoints, validation evidence and rulings. [Source manifest](data/source-manifest.json) records hashes and counts. |

The graph has **101,531 nodes and 227,734 directed edges**, including **30,837 explicit sampling nodes** along original geometry. It preserves source connectivity and parallel ways. There is no inferred free-space navigation mesh. Source audits include 18,016 crime rows, 117 reporting polygons, 10,511 fixture records and 17,071 valid sidewalk polygons.

Crime remains area-level reported context. Fixtures do not prove illumination. Surface tags do not establish current condition. Familiarity is explicit and inactive by default. Coefficients are uncalibrated prototype preferences declared before case evaluation. The [data method](docs/data-method.md) explains how coverage can influence the objective.

## Verification

```powershell
python -m unittest discover -s tests -v
node --check web/app.js
node --check tests/browser-qa.cjs
```

HTTP tests require local socket access. If a restricted sandbox blocks loopback clients, run them in a normal local terminal.

Optional real-browser QA requires Playwright and its Chromium browser, or installed Edge through the channel setting. It reads actual built data but uses separate temporary review state:

```powershell
# Set these only when Python/Playwright are not already resolvable.
$env:NAV_INSPECTOR_PYTHON = 'C:\Path\To\Python312\python.exe'
$env:NAV_INSPECTOR_NODE_MODULES = 'C:\Path\To\node_modules'
$env:NAV_INSPECTOR_BROWSER_CHANNEL = 'msedge'
node tests/browser-qa.cjs
```

Evidence stays in ignored `.local/qa/` unless `NAV_INSPECTOR_QA_DIR` is set. It may show private geometry. QA covers both journeys, source/edge inspection, partial costs, familiarity, flags, exports, desktop, 375px touch layout and basemap failure. It does not validate physical conditions or safety effectiveness.

## Earlier research, in reading order

1. [All proposed features](02-research/feature-inventory.md). A section-by-section reminder of the paper, including supporting capabilities and original evaluation targets.
2. [Startup evaluation](02-research/startup-evaluation.md). Competition, demand, market scenarios, technical corrections, business models, risks, and the recommendation.
3. [Routing technology inspection](02-research/routing-technology-inspection.md). Multiple-route limits, personal street costs, release-pinned source inspection, and three synthetic live API observations. The market report's [source register](02-research/sources.md) is also available.
4. [Proposed project idea](01-project/project-brief.md). A narrower customer, problem, initial scope, and expansion conditions.
5. [Validation plan](03-validation/validation-plan.md). Interviews, field comparisons, paid-pilot tests, and decision gates before software development.

The later [Boston street-data audit](02-research/boston-street-data-audit.md) inspects actual crime, lighting, sidewalk, ramp, pavement, 311 and work-zone records. It also shows a proposed familiarity and multiple-route comparison without implementing the product.

The [historical crime proposal](02-research/historical-crime-routing-proposal.md) checks 2023-2026 coordinate coverage and explains how a bounded historical layer could combine with lighting, street conditions and familiarity. It includes a hypothetical three-route example and a proposed validation plan written before implementation.

The focused [routing algorithm note](02-research/routing-algorithm-note.md) compares A* and Dijkstra, proposes the pedestrian graph and cost model, and explains multiple-route, time-dependent and hard-detour constraints. It precedes a full product specification.

The [Cambridge and Esplanade source preflight](02-research/cambridge-source-preflight.md) identifies real sources for the founder's local cases. Cambridge crime locations are approximate, and source ownership and observation dates constrain the prototype. The preflight predates graph construction.

## Research status

Research date: November 28, 2026. Vendor descriptions establish advertised features, not independently measured performance. Prices vary by country and purchase channel. Market calculations distinguish published counts from assumptions.

The original white paper is an internal working draft supplied for analysis. Its DOCX and extracted text remain outside this public repository. The [feature inventory](02-research/feature-inventory.md) identifies the source and its digest.

The assessment includes an inspection of the public MBTA GTFS feed published November 27, 2026. The [feed audit](02-research/mbta-feed-audit.md) records its identity, counts, method, and limits. No field navigation test, customer interview, paid pilot, or product benchmark has been completed.

The later routing inspection includes three low-volume synthetic requests to the public Valhalla demo. They tested alternatives, a street-cost overlay, and departure-time awareness. They do not validate safety, profile quality, or a production deployment.

The November 28 street-data audit found a current crime feed with missing coordinates for all November incidents, recent 311 maintenance reports, mapped lighting assets without verified operating status, and aged condition observations. These findings constrain the proposed pilot and do not establish current street-level safety.

Related prior work: [Safety_Routing_Algorithm](https://github.com/YousefAlSalqan/Safety_Routing_Algorithm). That repository was inspected only for its README and file listing. Its implementation has not been audited or changed by this research.

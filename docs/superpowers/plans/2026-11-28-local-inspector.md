# Local Route Inspector Implementation Plan

> **For agentic workers:** Use the executing-plans workflow inline for this authorized build. Retain the user's requirement for detailed documentation and commits. One fresh whole-change reviewer checks the final implementation.

**Goal:** Run a local browser map that exposes a real walking graph, actual evidence and one combined route for each approved case.

**Architecture:** Python standard-library data acquisition, graph/evidence processing and loopback HTTP service. Vanilla JavaScript plus pinned Leaflet renders local GeoJSON and exposes source/evidence inspection. Cached raw snapshots and residential-case data remain local.

**Tech Stack:** Python3.12, HTML/CSS/JavaScript, Leaflet, unittest, browser QA with bundled Playwright.

**Spec:** `docs/superpowers/specs/2026-11-28-local-inspector-design.md`

## Global constraints

- One combined recommended route per case. No anticipated safety ordering.
- Preserve source resolution and uncertainty, especially reporting-area centroids and lighting inventories.
- Bound server to127.0.0.1, restrict file/API access and retain private configuration outside Git.
- Document code, provenance, engineering decisions and meaningful validation.
- No production deployment, cloud account, external message or paid service.

## Review focus

- Missing/incomplete source response must fail visibly and preserve a valid cache.
- Parallel/blocked/disconnected edges and partial endpoint geometry must retain correct routing semantics.
- Unknown crime/light/condition coverage must not become a false safety claim.
- Source text, CSV values, paths and local POST requests cross trust boundaries.
- Map interactions, exports and local annotations must work at desktop and mobile widths.

## Task1: Reproducible real source snapshots and graph

Files: `inspector/geo.py`, `inspector/graph.py`, `inspector/acquire.py`, `inspector/build.py`, `tests/test_graph.py`, `data/source-manifest.json`.

Produces a frozen graph with nodes, directed edges, adjacency and source IDs; cached source manifest; graph GeoJSON; graph/source audit. Public helpers are documented. Source adapters consume GeoJSON or OSM JSON, not private APIs.

- [x] Write graph tests for path identity, pedestrian access, one-way foot rules, no-path and A*/Dijkstra equivalence. Observe failures before implementing the graph.
- [x] Implement geometry, indexed source matching and OSM import. Check coordinate ranges, feature counts, duplicate IDs and snapshot hashes.
- [x] Build the actual bounded network and inspect endpoint/connected-component results.
- [x] Run tests and commit the source/graph checkpoint with method and limitations.

## Task2: Evidence, combined routes and case audit

Files: `inspector/evidence.py`, additions to `inspector/build.py`, `tests/test_evidence.py`, `docs/cases/01-central-esplanade.md`.

Consumes frozen source features and graph. Produces enriched edge evidence, coarse crime areas, source/coverage summaries, case inputs and combined route outputs. Case routing returns ordered edge IDs, geometry, physical time/distance, score components and Dijkstra verification.

- [x] Write tests for centroid handling, absent evidence, familiarity nonnegativity, segmentation behavior and identical context on shared edges. Observe failures.
- [x] Implement declared fixed model, source association and neutral endpoint selection. Keep private case data local.
- [x] Compute both actual cases and record the public first case without tuning to expected results.
- [x] Run tests and commit model/case documentation, provenance and unresolved data gaps.

## Task3: Loopback map inspector

Files: `inspector/server.py`, `web/index.html`, `web/app.js`, `web/styles.css`, pinned `web/vendor/leaflet` assets, `run-inspector.ps1`, `tests/test_server.py`.

Consumes local built dataset. HTTP interfaces: `/api/status`, `/api/layers/<allowed-name>`, `/api/route` and `/api/flags`, with documented request/response contracts. Static files are restricted to the web root. A* route requests include case/scenario and bounded known-edge IDs.

- [x] Write API tests for status/route shape, invalid case/layer, traversal attempts, request limits and local flag validation. Observe failures.
- [x] Implement source/edge inspector, layers, scenario/case selection, familiarity, local flags and exports. Avoid unsanitized source HTML.
- [x] Verify endpoint responses and browser behavior at1280px and375px with screenshots, including tile failure.
- [x] Commit the working browser checkpoint with commands, evidence and remaining limits.

## Task4: Documentation, review and delivery

Files: `README.md`, `docs/code-guide.md`, `docs/data-method.md`, `docs/development-log.md`, first-case report and verification evidence.

- [x] Explain every module and public function, run/rebuild/inspect commands, decisions and source licensing. Review changed code for behavior-preserving simplification.
- [x] Run full tests and browser QA. Check public diff for residential data, raw records, secrets and unexpected files.
- [x] Dispatch one fresh whole-change reviewer with baseline, plan, code/specialty instructions and evidence. Address material findings with reproducing tests.
- [x] Commit and push detailed checkpoints, start loopback app and request the actual inspector panel for the user. Live API/browser checks pass. The panel request is queued, with the working local URL provided directly. Report the observed result and material limitations.

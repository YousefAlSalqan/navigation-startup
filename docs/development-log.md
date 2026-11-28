# Development ledger

This file records implementation progress and changes of judgment for future inspection. The founder requested that decisions and commits remain detailed. Entries distinguish observed evidence from assumptions and implementation choices.

## November28,2026: start

- BASE: `011541df3047c8337e0702f587d4b12c618a20c7`, clean research-only checkout. Feature branch `feat/local-route-inspector`.
- Authorization: founder approved the proposed interactive inspector and requested documented code, cases and detailed commits. Implementation hold is superseded.
- Behavior baseline: local `navigation-inspector-build-2026-11-28/baseline.md` under the task-artifact directory. No prior runtime behavior exists to preserve. Research remains protected.
- Ruling: use native inline execution in the existing checkout on a feature branch. The user already authorized execution. Repeated plan-approval prompts would not add authorization. A fresh builder check and final review will challenge the design.
- Ruling: retain this public ledger and decision register. They are part of the requested engineering record, rather than disposable plan workspace.
- Runtime: bundled Python3.12.14 works. Windows' default python alias does not. Node24.16.0 and bundled Playwright are available for QA. The app itself is planned without Python third-party runtime packages.
- Actual source discovery:117Cambridge reporting areas match all nonnull crime-area codes. Source sidewalk polygon file has9non-area geometries to exclude from polygon operations. Raw files stay local.
- Source retrieval: first Overpass endpoint returned406. A documented mirror request is pending. No empty response is accepted as a valid graph.
- Builder check: a fresh software-engineer reviewer read the spec/plan and found nothing important left to resolve.
- Ruling: the mirror timed out, so source ingestion will use the actual Geofabrik Massachusetts PBF and pinned pyosmium4.3.2. The official PyPI release has a Python3.12 Windows wheel. This adds an import-only dependency while keeping the local app runtime small.

## Data and routing checkpoint

- Actual bounded OSM snapshot: November 27, 2026 at 21:21:21 UTC. The first graph had 71,323 used source nodes and 168,352 directed edges.
- Correction before delivery: a 587-metre bridge edge's midpoint incorrectly applied one Cambridge area's context to its entire span. Source geometry is now subdivided into segments of at most 20 metres. The graph has 102,807 nodes, including 31,484 explicitly identified sampling nodes, and 231,320 directed edges. Source topology is preserved.
- Actual evidence: 18,016 source crime rows, 745 selected reports in the fixed two-year window, 117 reporting areas, 10,162 light inventory points and 17,071 valid sidewalk area geometries. Nine non-area sidewalk geometries are excluded and audited.
- Access discovery: the Esplanade Association's current FAQ includes a walk-through exception to dawn-to-dusk hours. The day journey is calculated. An evening destination visit is held for verification, rather than flattening the exception into a universal closure rule.
- Initial real results: public day journey approximately 1.94 km and 23 minutes. Cambridge crime polygons cover about 85% of that route. The private pub case selects The Plough and Stars among three verified candidates by physical distance, before preference routing. Results do not establish either route's probability of harm.
- Verification: 16 focused standard-library tests pass. A* and Dijkstra agree exactly on generalized cost for the three permitted real case/scenario combinations. UI and physical field verification remain outstanding at this checkpoint.

## Browser and entrance checkpoint

- Corrected another source interpretation: a bridge deck's overlap with the park outline is not an entrance. The builder now selects a connected ground path and pins its source edge. A test also prevents coincident coordinates from jumping between disconnected levels.
- Final public endpoint is node `8560955247` on way `826552801`, the represented Massachusetts Avenue ramp ground connection. The combined day route is 2,032.667 metres and 1,451.905 physical seconds. Cambridge historical area coverage is about 82.0%. A*/Dijkstra cost difference remains zero.
- The original 1.94 km intermediate result above is retained as history, not the delivered route. No coefficients changed to obtain an expected ranking.
- The workbench exposes actual graph, sampling nodes, reporting areas, fixtures, sidewalk polygons/centerlines, raw edge evidence, source dates, unknowns, familiarity, review flags and local exports. Partial endpoint contributions use route length, while raw inspection retains full source-edge values too.
- Browser QA: real headless Edge through Playwright, 1280px desktop and 375px touch layout, both cases, all seven source/display layers, source and edge inspection, partial costs, explicit familiarity, isolated review flags, downloads, evening access hold and basemap failure. The latest run passes 27 checks with no unexpected console/network errors. Browser state is separate from the normal local profile.
- An initial HTTP test/browser attempt was blocked by the execution sandbox's loopback restriction. The same checks run successfully with ordinary local socket access. The node-repl helper also failed before browser launch, so QA uses the installed Playwright library directly. These are recorded environment limitations, not suppressed application errors.
- Source snapshots and private products stay ignored. A completed local build marker detects mixed products at service startup. Public source metadata excludes local paths, residential configuration and hashes of private outputs.
- Simplification pass: compact evidence serialization shares reverse-edge records, explicit cache predicates replace a dense conditional, CSS is readable source, and no framework/database/cloud setup is added. No existing research document is deleted. README reflects the authorized local implementation.

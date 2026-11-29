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

## Independent review and final fix pass

- Reviewed range: baseline `011541df` through `bdd66df`, by a fresh read-only reviewer. All material findings were accepted. Review did not approve the final amended code, and no second review is implied.
- Final: fixed staged source promotion. Empty geometry/history, capped/inconsistent crime responses, empty DCR IDs and corrupt PBF cannot replace accepted bytes. Accepted receipts preserve actual query/time/hash/count and reject altered cache inputs. `review-red.txt` and `receipt-red.txt` capture failures before the corrections. The real truncated PBF also fails parsing with `unexpected EOF`.
- Final: fixed lost observations and failed-write memory updates. Local state retains history by graph revision, including importer semantics. New familiarity is inactive. Earlier notes remain read-only with source IDs. Persistence succeeds before memory/revision commits. Tests cover refresh and disk failure.
- Final: fixed uncredentialed shortcuts and explicit separate-sidewalk carriageways. Node/way restrictions use the same precedence. Mapped crossing ways remain available. The actual final public recommendation contains zero separate-sidewalk road edges.
- Final: fixed source/provenance drift. Built centerlines, product hashes and code receipts are checked at startup. Validation caught that the research DCR inventory covered a smaller box. A new full-region download has 1,946 verified IDs, giving 10,511 total fixture records. The old 1,597-record source remains in research artifacts.
- Final: added bounded directional graph/source-layer and exact-edge evidence downloads. Fixed private viewport disclosure by defaulting remote tiles off before map movement and retaining attribution. Explicit optional tile opt-in is tested with locally intercepted responses.
- Final: fixed delayed selection, close and note-confirmation races. Browser requests are deliberately reordered to verify the selected edge stays correct. Local state revisions prevent an old mutation response from replacing newer browser state.
- Final dataset: 101,531 nodes, including 30,837 sampling points, and 227,734 directed edges. Weak-component BFS finds 129 components, largest 99,855 nodes. The final public route is 2,032.600 metres, 1,451.857 physical seconds and 1,631.905 preference seconds. Historical coverage is about 82.0%. The three permitted actual cases retain zero A*/Dijkstra objective difference. Coefficients did not change.
- Final checks: 41 unit/API checks and 37 actual-data browser checks pass. Some newly added checks were written after their implementation. The red/green claim applies to the recorded reproductions above, not every test in the repository.
- Ruling: field access, functioning lamps, actual illumination, current defects and harm reduction remain unverified. The expressly bounded pub candidate list is not exhaustive. Earlier unrelated work and production systems remain outside scope. Cost if mistaken: an unsupported real-world claim. The UI/documents retain the limitations and the park-destination access hold.
- Final: minor follow-up deferred: show matching saved observations inline in the edge panel. All current/prior observations are already readable in the source dialog. Public-only browser QA is supported conditionally, while the recorded full replay uses both actual configured cases.

## GitHub and local handoff

- Published `feat/local-route-inspector` and opened [draft PR #1](https://github.com/YousefAlSalqan/navigation-startup/pull/1). The draft contains the implementation, evidence, limitations and pinned decision/code/case references.
- Detailed checkpoints: `9358e93` approved scope/provenance, `0c0c4ab` real graph/model, `24b8fbe` local workbench, `bdd66df` complete contracts/case documentation, and `15528c3` independently identified source/access/privacy/state fixes. This final handoff entry is another documentation commit.
- Current runtime was restarted from the amended implementation on IPv4 loopback. Live checks return two cases, 101,531 nodes, 227,734 directed edges, a 2,032.600-metre public route and inactive familiarity. No QA notes enter the normal profile. A browser-panel open request was queued for this chat. The live URL is `http://127.0.0.1:8765`.
- Final unit evidence: 41 tests pass. Final actual-data browser evidence: 37 checks pass, no unexpected console/network errors. Source/build hashes validate, whitespace checks pass, no local raw/private files are tracked, and the eleven protected research/project/validation files have an empty diff.
- Finishing choice follows the existing GitHub publication authorization: retain the feature branch and a draft review surface. The local checkout remains available for iteration. Existing detailed research stays on the base revision.

## Founder amendment: enable Esplanade evening inspection

- Starting revision `f018106`, clean feature branch. After the assistant explained the case-wide access gate, the founder instructed: "well remove that rule for now". This supersedes E14's blanket evening block and is recorded as U10.
- Removed the pre-search exception only. Day/evening now use the same existing A* path with their normal lighting context. Park-hours facts remain informational. Mapped access/conditional restrictions, source data, coefficients, endpoint selection, privacy and local review state retain their contracts.
- The replacement evening regression failed on the old guard, then passed after removal. The full 41-test suite passes. Real-browser replay passes 38 checks, including successful public evening routing and positive lighting cost, with no console/network errors.
- Actual evening output with inactive familiarity: 2,032.600 metres, 1,451.857 physical seconds, 116.922 lighting preference seconds and 1,748.827 total preference seconds. All four case/scenario A*/Dijkstra checks agree. The former three computed routes retain identical stable values and geometry. Source and graph/evidence/centerline hashes are preserved. No source refresh or weight tuning occurred.
- Source/build caches were regenerated coherently and the verified owned loopback service was restarted. A direct live evening request now succeeds. The optional in-app tab refresh helper failed before initialization, so the existing browser tab needs a normal refresh to load amended explanatory copy.
- Baseline and evidence: local `navigation-evening-unblock-2026-11-28/baseline.md`, `before.json`, `red.txt`, `unit-tests.txt`, `verification.json` and `browser-qa/browser-qa.json`. Only sanitized fingerprints/metrics are recorded outside ignored private products. Simplification review confirms direct branch removal without a new override mechanism. No new dependencies, schema or infrastructure.

## Test 2: demonstrate an actual path change

- Starting revision `68e2104`, clean branch. The founder requested a route that changes under existing parameters and asked to see the second test before reviewing street names. This is a research comparison, with no app or model change.
- Screened 49 reachable public-crossing pairs with unchanged coefficients and inactive familiarity. Twenty changed at least one edge. Rejected the initially strongest edge-overlap candidate because it primarily changed sidewalk sides, with only 13.85 metres lateral separation. Do not equate edge-count changes with a different street corridor.
- Selected the shortest of three screened journeys with the largest sampled separation, 88.69 metres. Actual day/evening routes are 1,692.043 and 1,682.993 metres. They share 1,268.684 metres. The evening branch outside the shared path is 414.309 metres. This deliberately selected example does not establish a representative success rate.
- Scored each candidate under both objectives. Day favors its path by 0.943 preference seconds. Evening favors the other by 4.981 preference seconds. Both A*/Dijkstra objective comparisons have zero difference. These small margins show sensitivity and ranking uncertainty, not measured safety benefit.
- Saved the complete public case report and actual GeoJSON, with node IDs, source hashes, components and reproduction code. The inline comparison contains sourced OSM context and an optional zoom to the changed section. Street labels remain for the founder's next review. No weights, source data, private origin, user familiarity or review observations were changed.
- Actual headless Edge inspection verified finite projected basemap/route geometry, both zoom states and a 320-pixel layout. Local evidence is `navigation-route-sensitivity-2026-11-28/visual-qa.json` with screenshots. Source fingerprints and the recorded diff verify the documentation/data-only change boundary. Existing runtime tests were not rerun for this documentation-only amendment.

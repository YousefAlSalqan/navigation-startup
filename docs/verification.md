# Verification record

November 28, 2026. Scope: the authorized local evidence inspector on `feat/local-route-inspector`, starting from research-only commit `011541df3047c8337e0702f587d4b12c618a20c7`.

## Observed checks

| Check | Result | What it establishes |
| --- | --- | --- |
| `python -m unittest discover -s tests -v` | 41 pass | Topology/access, separate sidewalks, staged source/schema/count/PBF failure, receipt integrity/query preservation, partial endpoints, sampling, objective floors, unknowns, immutable built layers, real HTTP, exports and transactional/snapshot-scoped observations. |
| A*/Dijkstra checks on actual products | Public day/evening and private day/evening are checked during every build | Priority-rule parity on frozen inputs. Shared implementation and uncertain source data remain limitations. The added public evening result follows the founder's U10 instruction. |
| Real browser QA | 38 pass after U10 | Both cases, seven layers, source/edge inspection, partial costs, familiarity, flags, exports, deliberate edge/close/note response races, private tile defaults/opt-in, persistent attribution, desktop/touch mobile and tile failure. Public evening now returns a route with a positive lighting contribution. |
| Browser errors | No unexpected console errors or failed requests in the recorded run | The original run distinguished the now-removed access hold. Current replay requires a successful public evening route and reports every HTTP error. |
| JavaScript syntax | `node --check` on app and QA script passes | Syntax only, supplemented by actual browser interactions. |
| Visual review | Public desktop, edge panel and full 375px mobile screenshots inspected | No observed horizontal overflow. A missing mobile heading space was corrected. Dense fixture dots are an inventory layer that can be toggled. |

Browser QA used headless installed Edge through bundled Playwright. The recorded public route became visible in under a second in the final runs. This is a local observation, not a cross-device benchmark. QA uses its own review-state file and does not add notes to the founder's profile. Private opt-in tile requests are intercepted locally during the consent test, so QA does not disclose that viewport to a provider.

The actual graph has 129 weakly connected components, with 99,855 of 101,531 nodes in the largest. This was checked by breadth-first search over undirected edge incidence in `O(V+E)`. Weak connectivity does not prove directed reachability, legal access or field correctness. Actual case routes have separate directed search checks.

## Independent review and correction

A fresh reviewer inspected the whole branch at `bdd66df`, the baseline, code, docs, raw graph, actual public route and recorded test/browser evidence. The reviewer found material defects. The final fix pass is the author's work with reproducing checks, not a claim that the reviewer re-approved a later revision.

| Before review | Corrected behavior and evidence |
| --- | --- |
| Empty/capped JSON or corrupt PBF could replace valid raw snapshots. | Staged semantic/completeness validation precedes promotion. Failing tests captured replaced bytes, then pass. A truncated copy of the actual PBF independently fails with `unexpected EOF`. |
| OSM refresh could discard notes, and a failed save could mutate memory. | Snapshot history is retained and readable. Writes commit only after persistence. Source/import changes create a distinct graph revision. Tests cover both refresh and disk failure. |
| Permit/purpose/timed restrictions and 69.34 m of separate-sidewalk road geometry were admitted. | Node/way access filters and separately mapped footway routing apply. Tests assert restricted shortcuts lose and mapped crossings remain. Final public route has no `sidewalk=separate` carriageway edges. |
| Receipt dates/queries were unreliable and raw centerlines could diverge from built provenance. | Accepted-source receipts retain actual identity/count/time and detect altered bytes. Built centerlines and build logic are hashed with the other products. |
| Graph/evidence downloads were incomplete, private tiles defaulted on, and delayed edge responses could retarget notes. | Bounded directional graph/layer and exact-edge exports work. Private tiles require opt-in. Deliberately reordered selection/close/flag responses pass browser checks. |

The original eleven research/project/validation files remain unchanged. The reviewer did not validate field conditions, an exhaustive pub catalog, prior unrelated work or production behavior. Those boundaries remain explicit. Minor follow-up: show saved notes directly in the edge panel. They are already readable in the source dialog, including prior snapshots.

Local evidence lives under the task-artifact folder `navigation-inspector-build-2026-11-28`: immutable `baseline.md`, complete `unit-tests.txt`, `browser-qa/browser-qa.json`, local screenshots and final verification notes. Private screenshot/route artifacts are intentionally not published. Browser replay is available in `tests/browser-qa.cjs`.

## Behavior baseline comparison

| Surface at the starting revision | Disposition |
| --- | --- |
| Eleven research/project/validation Markdown documents beyond README | Preserved by file/diff comparison. Their historical findings are not silently rewritten. |
| README research entry point | Authorized change. It now describes the approved local implementation and still links earlier research. |
| Application, API, routes, exports and tests | Authorized additions. None existed in the baseline. |
| Local snapshots and residential case/profile | Authorized local additions, ignored by Git. No raw incidents, residential origin or private route geometry is published. |
| Database, hosted infrastructure, deployment, paid APIs and jobs | Absent in the baseline and not added. No production-system verification is claimed. |
| Original white paper and separate prior routing repository | Outside the change boundary and untouched. |

The preimplementation checkout was clean. There were no preexisting tests or runtime behavior to execute. A passing suite is not proof of total preservation or street correctness. The comparison combines executable tests, actual data checks, browser observations and complete diff inspection.

## Open evidence gaps

Physical field access, exact entrance signage/hours, the start approach gap, shared-road crossings, functioning lamps, actual illumination and current sidewalk defects remain unverified. Crime categories, recency/area-density choices, unknown priors and preference coefficients remain uncalibrated. Reporting-area boundary history and pub-catalog completeness are unresolved. There is no demonstrated reduction in harm, completed customer interview or paid pilot.

The [decision register](engineering-decisions.md), [data method](data-method.md), [case report](cases/01-central-esplanade.md) and [development ledger](development-log.md) retain these limitations alongside the working result.

## Founder-requested evening unblock

Starting revision `f018106`: the founder explicitly removed the blanket public evening gate for now (U10). The replacement regression failed on the old pre-search exception, then passed when the two-line guard was removed. The full suite still passes 41 tests. The updated real-browser run passes 38 checks with no console/network errors. A live request to the restarted normal service returns the evening route successfully.

Separate immutable baseline/evidence is retained locally under `navigation-evening-unblock-2026-11-28`. Source files and graph/evidence/centerline products are byte-identical. Stable geometry and metrics for the other three case/scenario results match their baseline fingerprints. Private configuration and saved review state are unchanged. All four actual A*/Dijkstra objective checks now agree. Search still has the same documented time/space bounds. Current field access remains unverified, with hours retained as information.

## November 29: whole-route solar amendment

Starting revision `4979c63`. The founder required daylight lighting to be zero, stronger nighttime crime preference, location/date/time-based twilight and whole-route influence when a walk reaches twilight. The [method](trip-daylight.md) records the assistant-selected interpolation, proposed 2x maximum history preference and conservative three-search policy.

The final full suite passes **54 unit/HTTP tests**. The real-data browser replay passes **48 checks**, including automatic departure controls, zero daylight lighting, a daylight start with later twilight, whole-route component consistency, DST-skipped-time rejection and visible stale-export rejection for both CSV and GeoJSON. The two intended HTTP409 responses and their browser validation messages are recorded explicitly. Latest replay has no unexpected console/network errors. An earlier replay recorded normal tile-image cancellations during map navigation. Inspection of vendored Leaflet's `_abortLoading` and `_removeTile` confirmed that obsolete requests are deliberately canceled. QA now retains canceled tile requests separately and continues failing on other request failures and HTTP errors.

A fresh read-only reviewer inspected `4979c63..582a63a`, independently matched all 22 protected file/absence comparisons, four public timed records and their three calculation-code receipts, and reran 19 focused tests. It found an important stale-familiarity export mismatch and misleading daylight label, plus malformed/blank temporal fields, a valid New Year walk rejected at arrival, and stale documentation indexing. There was no critical finding. The author corrected every finding in one fix pass, with recorded RED reproductions and GREEN checks. This is not a claim that the reviewer re-approved the later corrected revision.

The corrected exports/inspection carry a source/familiarity consistency token. Changed source semantics or another tab's familiarity update reject stale requests with HTTP409 and a recalculate message. Notes alone do not invalidate downloads. Explicit blank temporal fields and malformed UTC-offset minutes fail instead of becoming defaults or normalized different times. Supported departure-year validation no longer rejects an arrival in the following year. The workbench labels the night factor correctly even when it is zero.

All accepted raw-source bytes, graph/topology/access bytes, case destinations, residential configuration and absent normal review state are preserved. Underlying evidence records, layers and audits are identical, excluding authorized model metadata. Both original daytime geometries, ordered edges, physical values and costs are exactly preserved. Model identity, nighttime history costs, amended reports, public replay receipts and build marker are authorized changes. No new runtime dependency, source acquisition, schema, cloud service or infrastructure was added.

Four actual public departure scenarios match Dijkstra exactly under their final fixed objective. The December 21 16:05 EST walk arrives at 16:29:12, with factor 0.442333 applied to every segment. Noon and June 21 at 17:00 EDT have zero lighting. Full night doubles the historical preference. Geometry stays the same in these cases. The verified owned localhost process was restarted and independently returns the same twilight result.

Local evidence is `navigation-trip-daylight-2026-11-29/baseline.md`, immutable `baseline.json`, `baseline-metrics.json`, `red-*.txt`, final `unit-tests.txt`, `verification.json`, `solar-reference.json`, `browser-qa/browser-qa.json`, screenshots and `live-verification.json`. No residential geometry or private screenshots are published. Physical access, functioning lamps, actual illumination, current defects, harm reduction and a global optimum across route-dependent temporal costs remain unverified.

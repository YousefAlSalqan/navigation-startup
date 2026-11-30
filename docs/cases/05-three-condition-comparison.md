# Three real corridors: history, lighting inventory and their overlap

Measured November 29, 2026 with model `experimental-0.2` at implementation revision `d08d2b95a4a63a2a6c704395c5d8d5edacd1c9c2`. Two selected journeys change streets between day and night. The third keeps the same path and exposes a crime-coverage gap. None establishes a reduction in real-world harm.

The founder requested three actual routes: high crime index, poor lighting, and both, compared between day and night. This experiment interprets those conditions using the existing historical-report and fixture-inventory proxies. It does not relabel them as observed crime probability or measured darkness.

Only public experiment records and documentation were added. Routing code, graph, source snapshots, coefficients, app case choices, normal familiarity/review state and the running service are unchanged. The product still gives one combined recommendation per query. These comparisons and factor ablations are research queries, not new alternate-route product modes.

## Inputs and selection

The screen classifies the physical time-only baseline before evaluating combined preferences. Otherwise, selecting a route that already avoids the targeted condition would misdescribe its input. An edge qualifies as high history at `H >= 0.75`. Sparse lighting inventory means `L >= 0.75`, equivalent to an unrounded midpoint fixture gap of at least 60 metres, or no fixture match within 200 metres. These are assistant-selected demonstration thresholds, not calibrated safety boundaries.

Displayed fixture distances are rounded to 0.1 metre. Classification uses the unrounded model value. Eight covered physical segments totaling 65.367 metres display 60.0 metres while falling slightly below the threshold. They must not enter the sparse class through rounding.

The bounded screen used crossings near a fixed 6-by-6 geographic grid plus four seeds surrounding the rare joint corridor. There were 2,721 eligible represented crossings and 27 distinct anchors. Of 226 attempted pairs separated by 600 to 2,400 metres in a straight line, 217 passed reachability, a 3,500-metre walking limit and at least 95% baseline crime coverage. Among those, 105 changed an edge. This deliberately searches for examples and is not a representative rerouting or safety-success rate.

| Category | Predeclared baseline condition | Qualifying screened trips |
| --- | --- | ---: |
| High history | At least 20% traversal time at H >= .75, under 5% sparse inventory | 25 |
| Sparse inventory | Under 5% high history, mean H <= .25, at least 15% sparse inventory, one sparse run >=100 m | 7 |
| Both | At least 20% high history, at least 10% sparse inventory, >=100 m meeting both on the same edges | 0 |

The source audit explains the missing third category. Of 503,559.967 metres of represented Cambridge-covered physical network, 21,696.282 metres qualifies as high history and 23,519.980 metres as sparse inventory. Only **224.350 metres** meets both on the same edges. No high-history segment has a fixture gap of 120 metres or more. These network totals retain parallel road/sidewalk representations and are not unique street-centerline lengths.

The third test uses a disclosed follow-up: ten pairs between five actual sidewalk/crossing/junction nodes around the small joint corridor, including trips shorter than the initial 600-metre separation floor. The 100-metre joint-exposure threshold is retained. One additional Water Street sidewalk control was inspected. Shortlisting eight high-history and all seven sparse-inventory candidates included geometric checks and single-factor diagnostics. The follow-up is not added to the original 217-trip count.

The high-history selection has a clear street change and a larger winning margin than the candidate with the most different edge length. The lighting selection has a clear street change reproduced by lighting alone. Another changed sparse-inventory candidate moved by only ten metres, and its change came from historical weighting rather than lighting, so it was rejected for that demonstration. The Water Street control has sparse inventory throughout its approximately 479-metre recommendation and remains unchanged day/night.

## Fixed model and query context

For an edge taking `t` physical seconds, the existing cost is:

```text
t × [1 + .40 H (1 + N) + .15 L N + .25 S + .20 F]
```

Day uses `N=0`. Full night uses `N=1`, enabling lighting and doubling the historical preference coefficient. That multiplier remains an assistant-proposed, uncalibrated preference, not an observed nighttime crime-rate ratio. Familiarity is inactive in every query. Surface inputs stay fixed and remain OSM cues rather than current condition surveys.

All six manual results were replayed through the actual production `route_case` function. Automatic departures at **12:00 and 20:00 EST on November 29, 2026** resolve to whole-route factors 0 and 1 and reproduce the respective edge sequences. These isolate the endpoints of the existing twilight interpolation without changing its policy.

All six final manual A* searches agree with Dijkstra, with a cost difference of exactly zero. Comparing paths always scores both under the same objective. Comparing a daylight total with a nighttime total alone cannot establish which path wins.

## 1. High history: Lee Street to Mount Auburn Street

Endpoints are [Lee Street crossing 5243079820](https://www.openstreetmap.org/node/5243079820), `[-71.1076272,42.3679104]`, near Massachusetts Avenue, and [crossing 7892371564](https://www.openstreetmap.org/node/7892371564), `[-71.1295292,42.3747204]`, on Mount Auburn Street west of Willard Street.

The baseline contains 595.011 metres at H >= .75, about 30.0% of traversal time, with no sparse-inventory segment. The day choice retains 373.640 high-history metres. The night choice retains zero under this threshold. Both have full represented Cambridge historical coverage.

| Measurement | Day recommendation | Night recommendation |
| --- | ---: | ---: |
| Distance | 2,001.627 m | 2,232.930 m |
| Physical walking time | 1,429.734 s, 23.83 min | 1,594.950 s, 26.58 min |
| Cost under day objective | **1,555.619** | 1,621.259 |
| Cost under night objective | 1,789.798 | **1,764.823** |

Night adds 231.302 metres and 165.216 physical seconds, about 2.75 minutes. Maximum sampled separation between route polylines is 161.426 metres, not a constant separation throughout the walk.

The shared approach follows Massachusetts Avenue toward Mount Auburn Street. The day route stays on Mount Auburn through its Harvard Square section. The night branch uses Holyoke Place, Holyoke Street, South Street, Eliot Street, Bennett Street and University Road before rejoining Mount Auburn Street. Small crossings/connectors remain in the ordered geometry. Names attached to unnamed sidewalks are nearby parallel-road associations rather than source-tagged turn instructions.

| Component under the same night objective, seconds equivalent | Day path | Night path |
| --- | ---: | ---: |
| Walking | 1,429.734 | 1,594.950 |
| Historical preference | 234.655 | 24.657 |
| Lighting inventory | 116.852 | 131.235 |
| OSM surface | 8.557 | 13.981 |
| Familiarity | 0 | 0 |
| Total | 1,789.798 | **1,764.823** |

Reducing historical preference cost by 209.998 seconds equivalent pays for the extra walking and other penalties. The night winning margin is **24.975 preference seconds**, about 1.40% of the competing night total. Historical night amplification alone reproduces the night path. Lighting alone retains the day path. This demonstrates historical-weight sensitivity within the model, not a safer detour on the ground.

## 2. Sparse inventory: Ames Street to Osborn Street

Endpoints are [crossing 7579360255](https://www.openstreetmap.org/node/7579360255), `[-71.0868279,42.35896]`, near Ames Street and Memorial Drive, and [Osborn Street crossing 7896983860](https://www.openstreetmap.org/node/7896983860), `[-71.0953547,42.362376]`, at State Street.

The baseline has 215.956 continuous sparse-inventory metres, about 20.5% of traversal time. Its mean H is .01018 and it contains no H >= .75 segment. Day and night choices both retain the same 83.441-metre sparse stretch. Night improves the continuous fixture-distance penalty elsewhere. A binary threshold count alone misses that distinction.

| Measurement | Day recommendation | Night recommendation |
| --- | ---: | ---: |
| Distance | 1,057.110 m | 1,060.267 m |
| Physical walking time | 755.079 s, 12.58 min | 757.334 s, 12.62 min |
| Cost under day objective | **760.993** | 761.074 |
| Cost under night objective | 830.218 | **829.318** |

Both approaches use Ames Street and connecting MIT footways toward Main Street. The day branch follows Albany Street and the connecting footway toward State Street and Osborn Street. At night the route continues on Main Street, then turns onto Osborn Street. The actual paths separate by up to 107.592 sampled metres despite nearly identical walking times.

Night adds 2.255 walking seconds while its surface preference is 2.173 lower. That leaves it only **0.081913 preference seconds worse during the day**. Under night scoring, both paths have the same 4.627 historical penalty. Lighting drops from 66.912 to 65.930, a reduction of 0.982517 preference seconds. The night winning margin is **0.900605 preference seconds**, about 0.108% of the competing total.

Enabling lighting alone reproduces the full-night path. This verifies that lighting can move the choice while exposing a fragile near tie. It does not show a large or robust safety improvement. All chosen day/night segments have represented Cambridge crime coverage. Fixture operation, brightness, obstruction and field access remain unverified.

## 3. Both: Cambridge Street to Line Street at Cooney Street

Endpoints are [sidewalk junction 7890240052](https://www.openstreetmap.org/node/7890240052), `[-71.1032045,42.3741165]`, beside Cambridge Street and Line Street, and [junction 13326105170](https://www.openstreetmap.org/node/13326105170), `[-71.1046694,42.3756826]`, at Line Street and Cooney Street.

The direct baseline is 225.541 metres, entirely in reporting area 613 with H=.8187957323. Its source area has 17 selected reports in the frozen window. A continuous **152.344 metres** meets both thresholds. Midpoint fixture gaps in the joint corridor are approximately 61.5 to 98.3 metres. These are inventory gaps, not observations of darkness.

The direct mapped corridor includes [sidewalk 845962868](https://www.openstreetmap.org/way/845962868) and [connecting footway 845711610](https://www.openstreetmap.org/way/845711610). Relevant source ways have no explicit access/opening-hours restriction tags. Current physical and legal access remain unverified.

| Measurement | Direct time-only baseline | Day recommendation | Night recommendation |
| --- | ---: | ---: | ---: |
| Distance | 225.541 m | 234.414 m | 234.414 m |
| Physical walking time | 161.101 s | 167.439 s | 167.439 s |
| Day objective cost | 223.657 | **204.876** | **204.876** |
| Night objective cost | 295.359 | **261.785** | **261.785** |
| Cambridge historical coverage | 100% | **18.21%** | **18.21%** |

Both scenarios select the same Cambridge Street connection and Line Street road representation. The path retains 155.614 sparse-inventory metres. Lighting cost increases from zero to 19.534 and historical cost doubles from 37.376 to 74.752. Costs change without changing the winner.

This is a coverage-boundary failure case. **191.728 metres, or 81.79% of the selected path, lies outside the Cambridge reporting polygons.** Those segments use the existing unknown prior H=.5. The observed direct corridor has H=.8188. The calculation therefore gives missing history a smaller penalty than the neighboring covered area. The selected path also has a lower OSM surface penalty, so the difference is not attributable to coverage alone.

The search minimizes its declared objective correctly. That objective cannot establish lower real crime on this detour. Describing this as verified avoidance of both conditions would be misleading. This experiment records the problem without changing priors, filling neighboring streets with Cambridge history, adding waypoints or tuning weights. A separate coverage-policy decision is needed before claiming safety benefits across this boundary.

## Sources and provenance

History uses 745 selected citywide reports from Street Robbery, Aggravated Assault and Larceny from Person. The fixed window is November 28, 2024 through November 28, 2026, with the latest selected report dated October 31, 2026. Report dates are not reliable occurrence timestamps. H is capped area-level recency-weighted density, with a 180-day half-life and scale of 200 weighted reports/km². It has no street-location precision or pedestrian exposure denominator.

The 10,511 fixture records mix city, park, noncity and bounded DCR inventories. City edits extend through 2024, park records through 2014, the noncity inventory derives from 2010 imagery, and the retained DCR item was modified in 2023. None establishes working illumination. Associations sample segment midpoints at up to 20-metre spacing. Surface tags do not establish current defects. These limits remain even when A* and Dijkstra agree.

The [machine-readable results](../../data/cases/05-three-condition-results.json) retain components, exposure lengths/fractions, ordered edge IDs, ablation matches, production checks, exact endpoint anchors and the bounded-screen summary. The [route GeoJSON](../../data/cases/05-three-condition-routes.geojson) contains all three baselines, day/night choices and labeled diagnostic paths. These are public mapped junctions, not the privately configured residential case.

| Frozen input | SHA-256 |
| --- | --- |
| Graph | `767e943cacd73abb631905dfaf6a35e2caa4945aa30874df7e1df1882730490b` |
| Evidence | `3745161fa1180b49ea6f01a6690bc2d6d3ec8a36ae1fd981e8bd5a7b08826c84` |
| Bounded OSM extract | `30824a79045710fe68da2d727d1e4d9b905e463ae16678be3edf55eaa13c15c1` |

OSM source time is `2026-11-27T21:21:21Z`. Geography derives from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under the ODbL. Official source identities, licenses, receipts and limitations are in the [source manifest](../../data/source-manifest.json) and [data method](../data-method.md).

## Reproduce and inspect

Use the accepted local build with these hashes. New source acquisition is a different experiment. From the repository root, use Python 3.12+:

```python
from inspector.build import BUILT, read_json
from inspector.evidence import Evidence
from inspector.graph import Graph

graph = Graph.from_dict(read_json(BUILT / "graph.json"))
evidence = Evidence.from_dict(read_json(BUILT / "evidence.json"))
tests = [
    ("history", "5243079820", "7892371564"),
    ("inventory", "7579360255", "7896983860"),
    ("both", "7890240052", "13326105170"),
]
for label, start, target in tests:
    for scenario in ("day", "evening"):
        # Read immutable evidence, with an empty known-edge set in both modes.
        cost = lambda edge: evidence.cost(edge, scenario)
        route = graph.route(start, target, "combined", cost)
        check = graph.route(start, target, "combined", cost, use_heuristic=False)
        assert abs(route["cost"] - check["cost"]) < 1e-6
        print(label, scenario, route["distance_m"], route["seconds"], route["cost"])
```

Single-factor diagnostics retain all daytime terms. History-only adds one more daytime historical penalty. Lighting-only adds the existing full-night lighting penalty. Neither changes evidence or coefficients. They remain labeled diagnostics in the public record.

The screen computes two edge-cost tables in O(E) storage and searches bounded anchor pairs. Pair enumeration is O(A²) because each eligible pair is an intended comparison. Each binary-heap A* has worst-case O((V+E) log(V+E)) time, including duplicate heap entries, and O(V+E) auxiliary space. It is not an all-pairs search over graph nodes. Street association and sampled separation use existing spatial buckets and exact segment tests. Worst-case work remains the visited candidate count, potentially quadratic for fully overlapping geometry. No graph-by-fixture scan, dependency or runtime optimization was introduced.

Local artifacts remain under `C:/Users/Dell/codex-task-artifacts/navigation-three-conditions-2026-11-29`: predeclared plan, source audit, corrected screen, targeted candidates, immutable baseline, production replays, comparison map and preservation verification. Browser inspection covered all three selections, changed-section controls, the disabled state for identical paths, calculation detail, regular width and 320-pixel width. Actual streets and paths render with both route styles, and no browser console errors were observed. Viewport changes were reset and the temporary preview closed. No physical walk or current lighting/condition survey was performed.

# Test 2: real day/evening route sensitivity

Measured on November 28, 2026 using revision `68e210449691a51beb0ec80a654f81964bd20361`, the existing frozen graph and evidence. This is a selected demonstration that the objective can change the path. It is not a representative benchmark or evidence that either route reduces harm.

This dated result uses model `experimental-0.1`. The founder's November 29 [trip-aware twilight amendment](../trip-daylight.md) adds night amplification of historical preference in model `experimental-0.2`. The original numbers and geometry below remain the earlier experiment, not a claim about the amended objective.

## Founder request and change boundary

The founder observed identical geometry in the two original journeys and requested an example where parameters change the route. They asked to see the second test before reviewing street names. The comparison therefore labels endpoints A and B and leaves street interpretation for the next review.

No routing code, coefficients, source snapshots, application cases, local familiarity or review notes changed. The app still returns one combined recommendation per query. This research compares two separate queries with identical endpoints, changing only the day/evening scenario.

The workbench's evidence-layer checkboxes control visibility. They do not enable or disable model factors. That distinction helps explain why toggling those layers does not move a route.

## Real inputs and selection

| Input | Value |
| --- | --- |
| A | OSM crossing node `7891074033`, longitude `-71.1094985`, latitude `42.3678197` |
| B | OSM crossing node `7628615282`, longitude `-71.1234281`, latitude `42.3762798` |
| OSM source time | `2026-11-27T21:21:21Z` |
| Evidence date | `2026-11-28`, the existing fixed crime window and inventory snapshots |
| Objective | Existing `experimental-0.1` combined preference cost |
| Coefficients | Historical `0.40`, lighting `0.15`, surface `0.25`, familiarity `0.20` |
| Familiarity | Inactive, an empty known-edge set for both queries |

Both endpoints are actual represented public crossing nodes, not a residential address or a newly snapped coordinate. Inspect their source identities at [A](https://www.openstreetmap.org/node/7891074033) and [B](https://www.openstreetmap.org/node/7628615282). Current field access remains unverified.

To find a visible example without tuning weights, the screen selected actual crossings near a fixed 3-by-4 coordinate grid inside the prepared area. There were 2,719 eligible crossings and 11 distinct nearby anchors. Of 49 reachable pairs with straight-line separation from 600 to 3,000 metres, 20 changed at least one edge between day and evening.

Edge changes alone exaggerated the first candidate. It had about 40% different physical edge length but only 13.85 metres maximum sampled lateral separation, largely a change of sidewalk side. It was rejected for this street-level demonstration. Three candidates shared the largest sampled separation, 88.69 metres. This test uses the shortest of those three journeys. This selection intentionally seeks a counterexample, so 20/49 must not be presented as a city-wide success rate.

## Observed paths

| Measurement | Day path | Evening path |
| --- | ---: | ---: |
| Total distance | 1,692.043 m | 1,682.993 m |
| Estimated physical walking time | 1,208.602 s, about 20.1 min | 1,202.138 s, about 20.0 min |
| Branch outside the shared path | 423.359 m | 414.309 m |
| Shared physical path | 1,268.684 m | 1,268.684 m |

About 75.4% of the shorter route is shared. The branches separate by up to 88.69 metres, measured from sampled graph vertices to the other route's actual line segments in both directions. This is a sampled geometric comparison, not a claim about field distance, visibility or personal security. The routes are not separated by 89 metres throughout.

The [public GeoJSON](../../data/cases/02-route-sensitivity.geojson) contains both actual ordered polylines, endpoint source IDs, component costs and the graph/evidence hashes. Its scenario names are not safety ratings. Geometry is derived from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under the ODbL. Source queries, acquisition receipts, additional licenses and limits remain in the [source manifest](../../data/source-manifest.json) and [data method](../data-method.md).

## Why the choice changes

The existing objective adds walking time and preference penalties. The following costs are seconds equivalent. They are not additional walking time or probabilities of harm.

| Component | Day path under day | Evening path under day | Day path under evening | Evening path under evening |
| --- | ---: | ---: | ---: | ---: |
| Walking | 1,208.602 | 1,202.138 | 1,208.602 | 1,202.138 |
| Historical reports | 24.538 | 30.360 | 24.538 | 30.360 |
| Lighting inventory proxy | 0 | 0 | 103.585 | 97.661 |
| OSM surface proxy | 8.139 | 9.725 | 8.139 | 9.725 |
| Familiarity | 0 | 0 | 0 | 0 |
| **Total** | **1,241.278** | **1,242.222** | **1,344.863** | **1,339.882** |

During the day, the longer path's lower historical and surface penalties overcome its 6.46-second walking disadvantage. It wins by only 0.943 preference seconds. In evening mode, the other branch's lighting penalty is 5.924 seconds lower. It then wins by 4.981 preference seconds, about 0.37% of the competing total.

That margin is small relative to unverified evidence quality. The example demonstrates a functioning preference-sensitive search, while exposing a fragile ranking that could flip after a modest data or coefficient change. The evening result is about nine metres shorter. A preference route need not always be longer.

Crime inputs remain reporting-area history. Lamps are inventory points with unknown current operation. Surface values are OSM tags, not current defect surveys. The selected route therefore cannot be described as demonstrably safer, better lit on the ground, or in better physical condition.

## Reproduce and inspect

Use the existing accepted snapshot and build, with the pinned revision's routing and evidence code. A moving source refresh is a different experiment. From the repository root, run this Python with the same Python 3.12+ interpreter used by the app:

```python
from inspector.build import BUILT, read_json
from inspector.evidence import Evidence
from inspector.graph import Graph

# Reuse accepted local products. Do not acquire sources or change user state.
graph = Graph.from_dict(read_json(BUILT / "graph.json"))
evidence = Evidence.from_dict(read_json(BUILT / "evidence.json"))
start, target = "7891074033", "7628615282"
routes = {}
for scenario in ("day", "evening"):
    cost = lambda edge: evidence.cost(edge, scenario)
    routes[scenario] = graph.route(start, target, "combined", cost)
    # Zero heuristic checks the same objective with Dijkstra's search order.
    check = graph.route(start, target, "combined", cost, use_heuristic=False)
    assert abs(routes[scenario]["cost"] - check["cost"]) < 1e-6
    print(scenario, routes[scenario]["distance_m"], routes[scenario]["cost"])

assert routes["day"]["edge_ids"] != routes["evening"]["edge_ids"]
```

Observed A*/Dijkstra cost differences were exactly zero for both queries. Both stored candidate paths were also scored under both objectives to produce the table, rather than comparing unlike totals across scenarios.

The screen, rejected sidewalk example, selected calculation, interactive comparison and browser evidence are retained locally under `codex-task-artifacts/navigation-route-sensitivity-2026-11-28`. They contain public route geometry. Baseline and final fingerprints establish that runtime sources and existing local graph, evidence, case reports and review state were not changed. Browser inspection confirmed projected roads and paths, both zoom states and a readable 320-pixel layout. No physical walk, illumination survey or safety-outcome evaluation was performed.

The screen reused the existing A* implementation. Spatial indexes narrowed exact point-to-segment checks when evaluating lateral separation and interpreting nearby source geometry. No router optimization, dependency, cache, database or infrastructure change was needed.

## Why the original journeys stayed the same

With inactive familiarity, both original journeys still use identical day/evening edge sequences. Evening adds 116.922 preference seconds to Central Square to Esplanade and 38.742 seconds to the private pub journey, without making another represented path preferable. A changed total score does not require a changed winner. Shared evidence, constrained connections and weak spatial variation can keep the same path optimal.

The public comparison introduces no assumed familiar corridor. A separate familiarity experiment must declare a hypothetical known-edge set explicitly or use actual familiarity entered by the founder. City tenure alone is not proof of knowing a particular street.

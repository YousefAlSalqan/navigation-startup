# Case 01: Central Square to the Charles River Esplanade

Observed November 28, 2026 using the OSM snapshot at **2026-11-27T21:21:21Z**, the hashed source files in the [manifest](../../data/source-manifest.json), and experimental model 0.1. This is the first public engineering case. The private residential journey remains in local build products.

## Founder intent and exact test interpretation

The founder chose Central Square, Cambridge, to the nearest legal Boston-side Esplanade entrance. They expected this familiar area to be benign, and explicitly required an unbiased result. The expectation is a hypothesis, not a label used by the algorithm.

The assistant selected public start coordinate **longitude −71.1038, latitude 42.3652**, a representative Mass Ave / Prospect area point. It is not an underground station centroid and was not a coordinate supplied by the founder. Its source-graph projection is **8.546 metres** away. That approach gap is drawn separately and excluded from modeled walking time. Its physical legality and exact intended starting corner need field confirmation.

The selected destination is the mapped ground connection from the Harvard Bridge / Massachusetts Avenue ramp into the park:

| Identity | Value |
| --- | --- |
| Ground connection node | [OSM 8560955247](https://www.openstreetmap.org/node/8560955247) |
| Ground access way | [OSM 826552801](https://www.openstreetmap.org/way/826552801) |
| Anchored directed edge | `826552801:8560955247>7808734910` |
| Coordinate | longitude −71.0898059, latitude 42.3521589 |
| Endpoint projection gap | 0 metres |
| Source-backed context | The Esplanade Association documents the [Massachusetts Avenue ramp](https://esplanade.org/pathways/) as a park access/pathway location. |

The official source supports the existence of the ramp. It does not prove the ramp's current field condition or the correctness of every OSM tag.

## Destination selection before preference routing

The builder assembles [Esplanade relation 17737456](https://www.openstreetmap.org/relation/17737456) from its actual member ways. A candidate must be a ground path crossing the park boundary, or a connected bridge/ramp meeting a ground park path. A bridge deck merely overlapping the park polygon is excluded as a destination.

There are 23 represented candidates in the bounded snapshot. Four require actual distance searches. The other 19 cannot improve the best result because their straight-line lower bounds already exceed it. This is nearest among represented candidates, not an exhaustive or field-certified legal-entrance claim.

| Evaluated node | Minimum represented walking distance |
| --- | ---: |
| 64065074 | 2,284.437 m |
| 7098563999 | 2,634.239 m |
| 64065060 | 2,792.356 m |
| **8560955247** | **2,016.659 m** |

The selected endpoint is frozen before the combined objective runs. The model cannot move the destination to obtain a preferred score. Its exact edge anchor also prevents snapping onto a disconnected level at the same map coordinate.

## Actual day recommendation

Familiarity is inactive. Day sets the lighting contribution to zero. The recommendation uses the actual represented network toward Massachusetts Avenue, across Harvard Bridge and down the connected access ramp.

| Quantity | Observed value |
| --- | ---: |
| Route distance | **2,032.600 m** |
| Modeled physical walking time | **1,451.857 s**, or **24.198 min** |
| Historical context contribution | 179.923 seconds-equivalent |
| Lighting contribution in day context | 0 |
| OSM surface contribution | 0.125 seconds-equivalent |
| Familiarity contribution while inactive | 0 |
| Combined objective | **1,631.905 seconds-equivalent** |
| Extra modeled physical time over internal time-only diagnostic | 11.386 s |
| A* versus Dijkstra objective difference | **0** |

The internal time-only diagnostic is not a second user recommendation. Only the combined route is shown. The objective is not an ETA, harm probability or calibrated safety score. The small surface contribution represents mapped surface cues. Current pavement condition remains unknown.

Cambridge historical polygons cover **1,666.016 metres**, about **82.0%** of the route. The other 18.0% has unknown history with an explicit 0.5 prior. Every sampled midpoint has an inventory fixture record within 40 metres. That does not show that those fixtures work, provide enough light or are unobstructed. OSM surface tags are present along the represented route. Explicit pedestrian ways represent about 96.4% of the distance. Remaining sections use a shared-road representation that requires crossing/sidewalk verification.

The model does not establish that this journey is safe. It also cannot support the founder's expected ranking of this case against the residential/pub case. Evidence resolution, unknown history across jurisdictions and unmatched current illumination/condition make that conclusion unsupported.

## Evening behavior

OSM tags the park's hours as sunrise to sunset. The Esplanade Association's [FAQ](https://esplanade.org/the-esplanade/esplanade-faqs/) describes dawn-to-dusk hours with exceptions for walk-through traffic and permitted events. The assistant initially blocked every evening query for this case before search. After the explanation, the founder explicitly instructed removal of that rule for now. Both scenarios now run through the existing graph and objective. Evening includes its lighting preference term. Hours remain visible and current physical access is unverified. This amendment does not alter mapped pedestrian access restrictions or turn a calculated path into verified park permission.

The rebuilt evening result with inactive familiarity is **2,032.600 metres / 24.2 modeled walking minutes**. Lighting adds **116.922 seconds-equivalent** to the objective, bringing the total to **1,748.827 seconds-equivalent**. These are preference costs, not additional walking time. A* and Dijkstra agree exactly. The three previously calculated case/scenario results and all source/graph/evidence hashes are preserved against the pre-change baseline.

That evening total records the November 28 model. The founder's November 29 [trip-aware twilight amendment](../trip-daylight.md) leaves this daytime result unchanged and adds nighttime historical preference amplification. Under the amended full-night override with inactive familiarity, the same public route totals **1,928.751 preference seconds**, including **359.847 historical** and **116.922 lighting**. The original dated result above is retained for inspection.

## Mistakes found and corrected during inspection

**Long source geometry hid a coverage boundary.** One bridge segment was approximately 587 metres long. A single midpoint matched Cambridge reporting area 203, incorrectly applying that evidence to the complete segment. The corrected graph adds explicitly labeled sampling points at no more than 20 metres along source geometry. It preserves source connections and leaves Boston-side unmatched portions unknown. Sampling spacing still does not improve crime's reporting-area resolution.

**Park polygon overlap was not an entrance.** The first boundary-based candidate could stop on an elevated bridge deck. The corrected method requires a ground path or connected bridge/ramp ground end. The public route changed from about 1.94 km to 2.03 km. The correct endpoint is anchored to its own edge, so projection cannot move it to a different disconnected level. Tests reproduce both grade/anchor failures.

**A partial endpoint edge needs partial costs.** The source inspector retains complete sampled-edge attributes. When a route uses only part of it, displayed route contributions use that actual portion and the raw record exposes both full-edge costs and route usage. CSV exports also retain partial lengths.

No coefficients were tuned to force a benign/sketchy outcome after these discoveries. They are corrections to geometry/evidence interpretation, not attempts to obtain the founder's expected ranking.

**A road had an explicitly separate sidewalk.** Independent review found 69.34 metres of the initial recommendation on primary-road geometry tagged `sidewalk=separate`. The revised importer excludes that longitudinal carriageway representation and retains the separately mapped footways and crossings. The final distance is 2,032.600 metres, with about 96.4% represented on explicit pedestrian ways. The remaining shared-road sections still require field review. This is a source representation correction, not a finding that an area is dangerous.

## How to verify it visually

1. Start the local inspector and select this public case in the day scenario. Fit the journey, then enable the graph and park boundary.
2. Inspect the Boston end of Harvard Bridge. Follow the represented ramp to node 8560955247, rather than stopping at a deck/park-outline intersection. Compare the source way and actual shared-node connections.
3. Turn on historical areas and inspect the bridge's Cambridge-to-unknown transition. Turn on fixture and sidewalk layers, then inspect raw dates/attributes. Do not treat dots as verified working lamps or `GRADE` as current condition.
4. Inspect the initial partial edge, its projection gap and route-only costs. Add a local review flag for any field discrepancy. Export GeoJSON/CSV for independent geometry review.

Field-check the initial approach, shared-road crossings, bridge pedestrian continuity, ramp access/signs, current hours and any closures. After dark, separately measure illumination/visibility and inspect lamp failures. Current sidewalk defects also require direct observation or a validated current-condition source. These checks remain outstanding.

# Why Central Square to the Esplanade does not switch routes

Measured November 29, 2026 against implementation `61e1e34798c439ce19a9d7e474ce8e9627c63b06`, model `experimental-0.2`, the accepted OSM/evidence snapshots and inactive familiarity. This is a calculation audit, with no product code, source, weight, profile or running-service change.

The actual existing browser tab showed Central Square to the Esplanade, automatic mode, departure **November 29, 2026 at 17:30 America/New_York**. It showed a 24.2-minute, 2.03-kilometre walk, 100% night influence, inactive familiarity and total preference cost 1,928.8. The source route is the represented Massachusetts Avenue / Harvard Bridge corridor and connected park ramp. Current physical access remains unverified.

## The route and its exact component costs

The recommendation has **182 physical edge parts**, **2,032.599603 metres**, and **1,451.856859 physical seconds**, or **24.1976 minutes**. Its snapped approach gap is separate from the modeled walk.

| Contribution | Day test, N=0 | Nov 29 at 16:05, N=0.500340 | Displayed Nov 29 at 17:30, N=1 |
| --- | ---: | ---: | ---: |
| Physical seconds | 1,451.857 | 1,451.857 | 1,451.857 |
| Historical-area preference | 179.923 | 269.946 | 359.847 |
| Lighting inventory preference | 0 | 58.501 | 116.922 |
| OSM surface preference | 0.125 | 0.125 | 0.125 |
| Familiarity preference | 0 | 0 | 0 |
| **Total preference cost** | **1,631.905** | **1,780.429** | **1,928.751** |

Every scenario selects the same ordered edge sequence. The day column is an explicit test override, not an assertion that 17:30 is daylight. The twilight departure arrives at 16:29:11.857 EST, while the displayed night departure arrives at 17:54:11.857 EST. The November 29 twilight factor differs from the earlier December 21 example because solar date/location/time are actually calculated.

The nighttime preference score rises by **296.845052**, approximately **18.19%**, while modeled walking time stays unchanged. These are seconds-equivalent preference costs, not additional walking seconds or a harm probability. A score of 1,928.751 does not mean a 32-minute walk.

For each physical part with duration `t`, the objective is:

```text
t × [1 + 0.40 H (1 + N) + 0.15 L N + 0.25 S + 0.20 F]
```

At the actual first 7.551382-metre route part, `t=5.393844`, `H=1`, `L=0.525705`, `S=0`, `F=0` and `N=1`. Its contribution is:

```text
5.393844 walking + 4.315075 history + 0.425336 lighting
approximately 10.134256 preference seconds, using unrounded inputs
```

`H=1` is a capped reporting-area historical density proxy, not a claim of maximum danger on that sidewalk. The partial route length is used, rather than charging a complete source edge twice.

## Actual competing paths

| Path | Distance | Physical time | Day cost | Full-night cost |
| --- | ---: | ---: | ---: | ---: |
| Combined recommendation | 2,032.600 m | 24.198 min | 1,631.905 | 1,928.751 |
| Time-only shortest walk | 2,016.659 m | 24.008 min | 1,656.620 | 1,987.892 |
| Best full-night route with Harvard Bridge spans excluded | 3,740.781 m | 44.934 min | 3,070.322 | 3,660.179 |

The time-only path is a diagnostic and is not exposed as a second product recommendation. It is **15.940 metres and 11.386 seconds shorter**, but has larger historical and surface penalties. The recommendation wins by **24.714826 day preference seconds** and **59.141407 full-night preference seconds**.

At night, choosing the recommendation over the time-only walk changes contributions by:

| Change | Recommended minus time-only |
| --- | ---: |
| Physical walking | +11.386 s |
| Historical preference | -70.875 s |
| Lighting preference | +1.011 s |
| Surface preference | -0.663 s |
| **Total** | **-59.141 s** |

The recommendation does not have a smaller lighting penalty in this comparison. Its historical proxy drives the preference. The maximum sampled separation between the two physical paths is **27.564 metres**, measured by projecting vertices to the other path's actual segments in both directions. Much of the difference is nearby sidewalk/crossing representation along the same main corridor. Their 893.964 shared physical metres should not be confused with the fraction of shared named streets.

For a meaningfully larger corridor comparison, the analysis temporarily excluded the actual Harvard Bridge span source ways `1115532803`, `29328400` and `826552798` from an in-memory graph copy. It then searched the remaining actual network with unchanged evidence/costs and fixed endpoints. The resulting detour includes mapped Pearl Street and Dr. Paul Dudley White Path ways. This is an explicitly constrained counterfactual, **not the unconstrained second-best path, an actual closure, or a newly offered route**. The product graph was not changed. Even that candidate's physical time alone, 2,696.064 seconds, exceeds the recommendation's complete night preference score, 1,928.751. Giving the detour zero evidence penalties would still not make it win under the current objective.

## Why changing departure time cannot create a better winner here

With fixed graph, endpoints and familiarity, every path's cost is affine in the same scalar `N`:

```text
C(path, N) = (1 - N) C(path, 0) + N C(path, 1)
```

If this same path is optimal at both endpoints, it stays optimal for every `N` from zero to one. For any competitor, its day and night cost differences from the recommendation are nonnegative. Their weighted blend is also nonnegative. A tie is possible in principle, but no intermediate factor can make a competitor strictly better.

For the measured time-only competitor:

```text
C(recommendation, N) = 1,631.905473 + 296.845052 N
C(time-only, N)      = 1,656.620299 + 331.271633 N
competitor disadvantage = 24.714826 + 34.426581 N
```

Night weighting actually strengthens the current winner's advantage over that path. A visible day/night switch is therefore not expected for this specific case under this model. It is not evidence that the time controls are disconnected, but it is also not a demonstration of useful day/night rerouting.

## What the available data can distinguish

- Every recommendation part has an inventory fixture within 40 metres of its sampled midpoint. Operation and illumination remain unknown. The lighting formula's uniform `0.5` floor contributes **108.889264** of the **116.921681** night lighting points, about **93.13%**. Only **8.032417** comes from additional fixture-distance variation. The floor is a uniform 7.5% of physical walking time at full night, not an equal fixed amount on paths of different durations.
- Historical polygons cover **1,666.016 metres**, about **82.0%**. The remaining **366.584 metres** use the explicit unknown prior `H=0.5`, contributing **104.738299** of the full-night historical preference. That is an uncertainty assumption, not observed crime along the uncovered section. The early 400.830 metres in reporting areas 501 and 411 use capped `H=1`, contributing **229.045542** night history points. These are area aggregates, not incident locations or sidewalk-specific measurements.
- Surface contributes only **0.125243**. It represents OSM surface tags rather than current pavement defects. Familiarity is inactive, so it contributes exactly zero and cannot change this comparison.

These limits can leave nearby routes with almost indistinguishable evidence. No weights were tuned to manufacture a visual change. Better verified illumination/condition data and comparison trips with competing plausible corridors are needed to test practical usefulness.

## What A* calculated

A* prioritizes `f = g + h`, where `g` is accumulated preference cost and `h` is a physical lower bound. The initial snapped endpoints are 1,852.710880 metres apart by Haversine distance. The existing conservative 2 m/s heuristic starts at **926.355440 seconds**. At the destination `h=0` and the optimal full-night `g` is **1,928.750525**.

The recorded final night search expanded **12,324 nodes**, versus **40,630** for zero-heuristic Dijkstra. Both return the same optimal preference cost, with difference **0**. The day A* expanded **9,313** nodes. These are observations on the frozen local graph, not a general performance benchmark. The shared relaxation core and uncertain physical evidence remain limits of this check.

The [public numerical record](../../data/cases/04-central-calculation.json) retains the exact component and comparison values. Full local calculation evidence is under `codex-task-artifacts/navigation-route-explanation-2026-11-29`, including the browser-observed input, script outputs and scoped preservation check. No implementation or user setting changed.

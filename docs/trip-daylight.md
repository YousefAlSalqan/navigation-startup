# Whole-route twilight and night influence

The founder's November 29, 2026 rule is about the predicted walk, not just its departure. If a 20-minute walk spends its final 10 minutes in twilight, the whole recommendation must reflect nighttime concerns. Lighting has no influence during a wholly daylight walk. Historical crime preference increases as darkness increases.

The founder did not prescribe a minimum overlap duration, a numerical crime multiplier or a solar interpolation curve. Those implementation choices are identified below and in the [decision register](engineering-decisions.md).

## Solar factor and scoring

The implementation calculates geometric solar-centre elevation at the actual route coordinates and predicted physical traversal instants. The [NOAA/Meeus solar calculation](https://gml.noaa.gov/grad/solcalc/calcdetails.html) uses date, Julian centuries, orbital corrections, solar declination and equation of time. The equations are checked against the [official calculator source](https://gml.noaa.gov/grad/solcalc/main.js). Everything runs locally with Python's standard library. A solar API never receives a residential location or journey.

The assistant selected these explicit boundaries and linear interpolation:

| Predicted solar conditions | Night factor `N` |
| --- | --- |
| Geometric elevation at or above -0.833° | 0, no lighting influence |
| Between -0.833° and -6° | Linear increase from 0 to 1 |
| At or below -6° | 1, full night preference |

The -0.833° apparent-sunset convention accounts approximately for refraction and the solar disk. The solar position itself remains geometric, avoiding a second refraction correction. The [National Weather Service](https://www.weather.gov/fsd/twilight) defines evening civil twilight as sunset through the sun's centre reaching -6°. Morning follows the reverse progression. No fixed 6pm cutoff or fixed twilight duration is used.

The maximum sampled factor expected over the walk applies to **every** segment:

```text
cost = physical_seconds × (
    1 + 0.40 × H × (1 + N)
      + 0.15 × L × N
      + 0.25 × S
      + 0.20 × F
)
```

`H` is existing reporting-area history, `L` the existing lighting inventory proxy, `S` existing OSM surface cues and `F` explicit unfamiliarity. During a wholly daylight walk, `N=0` and lighting contributes exactly zero. At a factor of 0.5, lighting is half-strength and history contributes 1.5 times its daytime preference. At full night, history contributes twice its daytime preference. Surface, familiarity, physical ETA and source evidence remain unchanged.

The maximum 2x historical multiplier is an assistant-selected, uncalibrated starting preference. It is not a finding that crime doubles at night. The source's report dates do not establish crime occurrence times. Unknown historical coverage remains unknown, including when its prior is amplified.

## Predicting the walk without changing A*

1. Calculate the existing combined daylight recommendation. Walk its actual geometry using cumulative physical segment seconds, then find the strongest sampled solar factor.
2. If the factor is zero, retain that daylight recommendation. Otherwise, recalculate the complete route with the factor fixed on all edges.
3. Inspect the recalculated walk's timed geometry. If it encounters stronger darkness than the factor used, make one final search at full night weighting. This conservative fallback prevents underweighting and ends the calculation.

Normal automatic routing therefore uses at most three A* searches. A* never receives an edge callback whose costs change during search. Its existing physical-time heuristic remains a lower bound because all added penalties are nonnegative. A zero-heuristic Dijkstra replay verifies each final fixed objective when requested.

The fallback is an assistant choice with a practical cost: a small increase in a detour's predicted darkness can trigger full night weighting while actual conditions remain twilight. A shorter weighted route can also retain a slightly stronger factor from the preliminary walk. These are disclosed conservative preferences, not hidden claims of exact exposure integration or global optimization across all route-dependent temporal objectives.

## Time, sampling and reproducibility

The API requires an explicit UTC offset for a supplied departure timestamp. Accepted calendar input is `YYYY-MM-DDTHH:MM[:SS[.fraction]]` followed by `Z` or `+/-HH:MM`, with up to six fractional-second digits. Invalid offset minutes are rejected before Python can normalize them. Equivalent representations normalize to the same UTC instant. Naive timestamps and explicit blanks fail. Supported UTC departure years are 1900 through 2100, while a valid walk can finish in the following year. Automatic requests that truly omit departure use UTC now, and the returned context records that instant.

The browser starts in automatic mode with a native departure-time control. Its timezone is displayed. Browser conversion accounts for that date's UTC offset, including DST. A nonexistent spring-forward wall time is rejected. A repeated fall-back time uses the browser's earlier occurrence, with the chosen offset shown in the result. An API caller can choose either occurrence unambiguously by supplying its explicit offset. Day and night test overrides remain available and do not infer a departure time.

The browser pins automatic route and CSV exports to the displayed departure instant and a consistency token covering accepted source/model semantics and the exact familiarity set. Source-edge inspection and edge exports receive that token and the exact resolved factor. If another tab changes familiarity, or a new build changes source context, a stale request returns HTTP409 and asks for recalculation. It cannot silently export a different path or night factor. Saved notes alone do not invalidate the token. Requests that omit a token retain the existing current-profile API behavior.

The browser fetches a successful route/CSV response before creating its local download. Stale-context messages are displayed in the workbench instead of being silently downloaded as an error file. The token is an input-consistency check, not authentication. No extra server-side route cache or persistent state is introduced.

Solar samples use original and derived graph vertices and cumulative physical seconds, not preference-cost seconds. The graph subdivides normal geometry to at most 20 metres. Modeled speeds are 1.4 m/s normally and 0.7 m/s on steps, bounding normal intervals to about 14.3 and 28.6 seconds respectively. The response reports its actual maximum interval and first observed twilight/night sample. That sample is not represented as an exact sunset-transition timestamp. Route endpoint approach gaps, signal delays, stops and walking-speed variation remain unmodeled.

Worst-case automatic search work remains `O((V + E) log E)` with a maximum constant of three searches, plus linear solar sampling in returned route vertices. Search auxiliary storage remains `O(V + E)`, with returned route geometry additional. No time-expanded graph, per-user graph rebuild, remote solar lookup or new persistent cache is added.

## Checks and limits

Solar tests compare winter/summer sunset brackets and an exact leap-day geometric elevation against NOAA's actual calculator source. Its checked SHA-256 is `3832956f24724eafacf9e18173b9299b1554d6252bed0784d9c9aca6d9f54856`. Reference sunsets at the public Cambridge coordinate are 16:14:50.978 EST on December 21, 2026 and 20:24:52.964 EDT on June 21, 2026. These are calculated reference values, not field observations. US Naval Observatory requests failed during verification and are not claimed as a second successful source.

Tests exercise a roughly 20-minute synthetic walk that starts near 16:05 and enters twilight during its final half. They assert that its first daylight segment receives the same positive factor as its last segment, and that daylight retains the previous physical geometry and costs. Another fixture prefers a slightly longer inventory-supported path and verifies that the conservative fallback does not undershoot its later darkness. HTTP/browser tests check explicit offsets, invalid timestamps, DST-skipped local times, exact zero daylight lighting, matched inspection/export factors and existing privacy/review flows.

The [real public replay](../data/cases/03-trip-daylight.json) uses the established 2,032.600-metre Central Square-to-Esplanade walk and the same frozen evidence snapshot:

| Departure | Predicted arrival | Whole-route factor | Historical cost | Lighting cost |
| --- | --- | ---: | ---: | ---: |
| Dec 21, 2026, noon EST | 12:24:12 EST | 0% | 179.923 s | 0 s |
| Dec 21, 2026, 16:05 EST | 16:29:12 EST | 44.23% | 259.509 s | 51.718 s |
| Dec 21, 2026, 18:00 EST | 18:24:12 EST | 100% | 359.847 s | 116.922 s |
| June 21, 2026, 17:00 EDT | 17:24:12 EDT | 0% | 179.923 s | 0 s |

Each final fixed-objective A*/Dijkstra difference is zero. Every segment in each replay shares the same factor. In the twilight replay, even the initial daylight segment has a positive lighting contribution. Geometry remains the same in this case. Different temporal costs need not change the winning path. These departure scenarios illustrate solar behavior on one snapshot, not forecasts of future crime, functioning lamps or park access.

The sun model cannot measure functioning lamps, illuminance, cloud cover, building shadows, tree canopy or current street condition. Historical intensity remains area-level context. The temporal change expresses the founder's requested preference behavior. It does not validate a safer route or a probability of harm.

# Real-data method and reproducibility

Built November 28, 2026. The machine-readable [source manifest](../data/source-manifest.json) records URLs, bytes, SHA-256, source dates, rights, count audits and model parameters. Raw snapshots stay in ignored `.local/raw/`. This report distinguishes observations, proxies and unknowns.

## Map and graph

The actual [Geofabrik Massachusetts OSM PBF](https://download.geofabrik.de/north-america/us/massachusetts-latest.osm.pbf) has a replication timestamp of **2026-11-27T21:21:21Z**. The bounding region is longitude −71.135 to −71.060 and latitude 42.345 to 42.380. The first Overpass endpoint returned HTTP 406 and a mirror timed out. The importer therefore used pinned pyosmium 4.3.2 to parse the real PBF. This fallback is an assistant implementation choice.

The clipped input contains 132,954 OSM elements. There are 105,422 retained source nodes, of which 70,694 participate in the supported graph. Long source segments are subdivided along their existing geometry at no more than 20 metres for evidence attachment. The final graph has **101,531 nodes**, including **30,837 derived sampling points**, and **227,734 directed edges**. Derived points have explicit `sample:` IDs with source lineage. They never join unrelated ways.

Supported ways include mapped pedestrian ways, paths, steps, living streets and a documented subset of shared roads. Cycleways require explicit foot permission. Vehicle one-way tags do not create foot direction restrictions. Foot-specific one-way and access tags do. Areas, construction, unsupported conditional access and restricted ways are conservatively excluded. Node access restrictions can block a segment. Missing references at the extract boundary remain disconnected. These rules are an inspectable subset of OSM pedestrian semantics, not a globally complete router.

This snapshot audits 4,707 unsupported ways, 835 pedestrian-access exclusions, 214 roads requiring separately mapped sidewalks, 162 area ways, 10 construction ways, two conditional-access ways and 3,143 missing/blocked source segments. Counts have different units where stated. Explicit permit, destination, customer and employee restrictions are excluded from uncredentialed through routing. Nodes follow the same pedestrian precedence, including unsupported timed access. Mapped footway crossings remain usable. Other shared-road representations still require field verification.

The source park multipolygon is [OSM relation 17737456](https://www.openstreetmap.org/relation/17737456). Its 18 outer member ways assemble by node identity. Entrances require a ground park path or a connected bridge/ramp meeting a ground path. A bridge deck overlapping the park outline is insufficient. Identified entrance edges are anchored during routing to prevent a projection onto another disconnected level.

OpenStreetMap data is under ODbL. The repository publishes code and source metadata, while this first build keeps derived graph snapshots local. A future distributed graph/database needs an ODbL distribution review. Visible raster tiles follow the [OpenStreetMap tile usage policy](https://operations.osmfoundation.org/policies/tiles/), including attribution and no prefetching.

## Historical reported crime

The actual [Cambridge Crime Reports](https://data.cambridgema.gov/Public-Safety/Crime-Reports/xuad-73uj) download contains **18,016 rows**, from January 2024 through October 31, 2026. Report coordinates are reporting-area centroids, and location text is approximate. They are not usable as exact incident positions.

All 117 non-null area identifiers in the inspected source match the city [Police Response Districts](https://www.cambridgema.gov/gis/gisdatadictionary/public_safety/publicsafety_policeresponsedistricts) `CADRA` identifiers. Exact identifier matching establishes a join, not historical boundary consistency. The app draws reporting-area polygons, never incident pins.

The experimental model selects Street Robbery, Aggravated Assault and Larceny from Person in a fixed window from November 28, 2024 through November 28, 2026. It deduplicates report-number/category/report-date/area combinations. **745 selected reports** remain. Other categories exclude 16,913 rows, the date window excludes 357, and one selected row lacks an area. Report date is not necessarily occurrence date.

Each report receives `2^(-age_days/180)` weight. Summed weight is divided by approximate polygon square kilometres. `H = min(1, weighted_reports_per_km² / 200)`. These are declared assistant parameters, not measured harm probabilities. There is no pedestrian exposure denominator, reporting-bias correction or statistical calibration. Different categories and area sizes can affect the result materially.

Segments outside actual Cambridge reporting polygons use **unknown history with H=0.5**. They do not receive zero crime. No Cambridge history is extrapolated over Boston. The neutral prior can still favor unknown coverage over a high observed proxy, so the route's coverage must accompany its objective. This version does not ingest Boston history, even though Boston was researched earlier.

## Lighting

The source inventories contain:

| Inventory | Records | Observation limit |
| --- | ---: | --- |
| Cambridge city street lights | 6,117 | Actual edit dates reach 2024. A later catalog modification does not establish a recent field inspection. |
| Cambridge park lights | 858 | Aged inventory, with 2014 edits and 2018 catalog changes. |
| Cambridge non-city-owned lights | 1,590 | Based on 2010 imagery and not field verified. |
| Bounded DCR street lights | 1,946 | Unique returned IDs match the full graph-region ID query. The public schema does not establish current operation or illuminance. |

The app displays **10,511 inventory records**, not 10,511 independently verified working fixtures. Inventories may overlap. The nearest record's actual raw attributes, source and age remain inspectable. DCR reuse rights are unresolved, so its raw data remains local. Cambridge GIS sources use PDDL 1.0.

The initial research DCR snapshot had 1,597 records over a slightly smaller rectangle. Receipt validation caught that mismatch. The original remains in local research artifacts. The accepted build uses a new complete 1,946-record download for the graph's actual bounding box. Retrieval date is separate from the aged inventory's observation/operating uncertainty.

For an evening sample, `L = 0.5 + 0.5 × min(nearest_distance/120, 1)`. With no record within 200 metres, `L=1`. Day sets the lighting term to zero. This weak inventory-support preference is an assistant choice. It is not measured brightness. It can prefer more completely mapped inventories, and cannot detect a failed, obscured or inadequate lamp. A field observation of darkness can conflict with dense inventory without either observation being discarded.

## Street surface and current condition

The city sidewalk file contains 17,080 records. **17,071 are valid polygon/multipolygon records**. Five Point and four LineString records are excluded from polygon matching and counted explicitly. Sidewalk centerlines contain 13,412 lines and are a separate display layer. The graph is not snapped indiscriminately to these lines because coordinate proximity does not prove shared topology, public access or level.

A containing sidewalk polygon is evidence of inventory geometry. A miss is not proof of sidewalk absence. The source's `GRADE` field has no verified current-condition dictionary, so it is displayed raw and never converted to a defect score. Planned construction and an old inventory are not asserted as current closure/poor condition.

`S` currently represents OSM surface cues only: asphalt/concrete 0, paved 0.05, paving_stones 0.10, wood 0.20, compacted 0.30, sett 0.40, cobblestone/gravel 0.50, unpaved 0.60, dirt/ground 0.70 and sand 0.80. Missing/unrecognized values use 0.25. Current street/sidewalk condition remains unknown everywhere in this first build. A zero surface cue does not mean a defect-free pavement.

## Familiarity and objective

The founder requested familiarity-sensitive routing. This first build uses explicit known sampled segments, stored locally and expanded to both directions. Empty familiarity is inactive. Once active, `F=0` for known edges and `F=1` elsewhere. Time in the city does not automatically establish familiarity with a particular street. Familiarity never changes the underlying reported history or fixture records.

The amended objective is `physical_seconds × (1 + 0.40H(1 + N) + 0.15LN + 0.25S + 0.20F)`. The four base coefficients were declared before evaluating either original case. The founder then required crime amplification at night and route-wide twilight influence. The assistant proposed a maximum 2x historical preference. These remain prototype preference values. There is no percentage-safe score, prediction of assault, or ranking engineered to match the founder's expected result.

`N` is one fixed whole-route night factor from zero to one. Daylight has `N=0`, so lighting contributes exactly zero. Full night has `N=1`, so lighting uses its full inventory proxy and historical preference doubles. Twilight interpolates. Crime outside Cambridge coverage remains an unknown prior, including when amplified. Report dates cannot establish an occurrence-time crime pattern.

The [trip-aware daylight method](trip-daylight.md) records solar boundaries, the predicted physical walk, conservative bounded rerouting, timezone/DST handling, sampling precision, source verification and all limitations. A predicted twilight portion influences the daylight portion too. The browser's manual day/night modes are explicit test overrides.

## Local products and refresh

`python -m inspector.acquire` reuses verified cached source files. `--refresh` is explicit and may change the dataset. Staged responses must pass semantic checks before promotion: nonempty/structured geometry, crime count/schema/cap checks, exact DCR IDs, and a complete PBF parse. Transport errors, empty valid JSON, malformed responses, inconsistent counts and corrupt/truncated PBF cannot replace the prior accepted file.

Accepted-source receipts record the actual query/URL, retrieval time, bytes, SHA-256, count and acceptance time. Reuse preserves the original query and retrieval time. The builder verifies cached bytes against receipts. The original research cache was explicitly adopted only after review. Original Cambridge timestamps are retained when their preflight receipts match by hash. Missing original transport timestamps remain null, rather than an invented date. A future reviewed legacy cache can use `--adopt-cache`. This is not a way to bless a changed file that already disagrees with a receipt.

`python -m inspector.build` regenerates evidence, cases and verification reports. The graph cache must match OSM input, sampling limit and importer/geometry code hashes. The local completion marker hashes graph, evidence, cases, park, reports, built centerlines, build logic and the public manifest. Startup rejects mixed products or stale build logic. Serving uses built centerlines, so refreshing raw data cannot silently change a layer under old provenance. Residential product hashes remain local.

Review state is retained by graph revision, including source and import semantics. New graph revisions start with inactive familiarity. Old observations remain read-only in the source dialog with their original IDs and timestamps. Saving new notes does not overwrite old snapshots. A failed disk write does not commit a change in memory. Monotonic state revisions prevent an older response from replacing newer browser state.

Private journeys disable remote basemap tiles before moving the viewport. Local graph/evidence remain available. The external tile provider receives viewed coordinates and client IP only if the operator explicitly enables that optional basemap. Public-source attribution remains visible with tiles off. Route, bounded graph/layer and selected-edge evidence exports are local downloads with IDs and provenance. Bounded layers explicitly report display truncation.

To reproduce the original numeric result, retain the exact downloaded files and match their hashes. Fetching a moving `latest` URL later is a refresh, not exact reproduction. Input timestamps, hashes, model and case-selection method must be compared when explaining changed output. There is no automatic background refresh.

Before operational use, field-check entrances, crossings, shared-road sections and endpoint approach gaps. Validate nighttime illumination and actual condition separately. Customer interviews, field navigation trials and any evidence that the model reduces harm remain outstanding.

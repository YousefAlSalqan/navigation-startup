# Boston street-level data audit

Research date: November 28, 2026. This report separates measured source properties from proposed product behavior. No application implementation or field verification has started.

## Decision in brief

Boston has enough public geometry and recent reported-maintenance data to investigate a small, verified walking pilot. The inspected sources do **not** support a current, precise street-by-street crime-risk score or a claim that an entire route is well lit tonight.

The most important finding is a break in crime coordinates. The public incident export was updated on November 28, but all 5,625 November incident records have null latitude and longitude. Lighting assets are mapped, but the newer inventory has zero populated inspection dates and only four populated lumen values across 71,019 records. Street-condition observations are mostly years old. Recent 311 cases are a useful additional signal, provided their reporting and closure limits remain visible.

Recommended proposal for discussion: combine valid walking access, checked pilot corridors, recent reported physical problems, and a separate familiarity preference. Keep current block-level crime comparisons disabled with this feed until an adequate source is established. Historical crime context remains a research option. This recommendation does not settle the founder's MVP decision.

The follow-up [historical crime proposal](historical-crime-routing-proposal.md) examines the older geolocated records as a bounded historical-pattern preference. It distinguishes that possible use from current incident precision and proposes evaluation before the user approves implementation.

## What was actually inspected

The audit used official City of Boston CKAN APIs, official Boston GIS service metadata and aggregate queries, published data dictionaries, and the City's 311 transition guide. Counts below are observations of the retrieved snapshot, not promised ongoing coverage.

For crime, the complete `YEAR=2026` filtered set was retrieved in three projected pages, containing 32,000, 32,000 and 12,491 records. Every page reported the same total, 76,491. For 311, all records in nine selected new-system categories and eight selected legacy categories were retrieved. The new-system file also contains 2025 cases, so all annual figures below explicitly filter case opening year to 2026. These are selected maintenance categories, not all hazards or all 311 cases.

Coordinate checks used a deliberately broad Boston-area rectangle. Passing means geographically plausible, not surveyed or matched to the correct block, sidewalk, fixture, or crossing. Catalog refresh dates, record edit dates, incident dates, case opening dates and physical inspection dates were treated separately.

Raw incident and service-request records, data utilities, aggregate evidence and source snapshots remain outside this public repository. The research artifacts are stored locally under `C:/Users/Dell/codex-task-artifacts/navigation-boston-data-audit-2026-11-28/`. No raw records or movement histories are published here.

## 1. Crime incidents: current feed, inadequate recent point locations

Official sources: [incident catalog](https://data.boston.gov/dataset/crime-incident-reports-august-2015-to-date-source-new-system), [catalog metadata API](https://data.boston.gov/api/3/action/package_show?id=crime-incident-reports-august-2015-to-date-source-new-system), and [public incident datastore](https://data.boston.gov/api/3/action/datastore_search?resource_id=b973d8cb-eeb2-4e7e-99da-c92938efc9c0).

The catalog identifies Boston Police as the source and assigns `odc-pddl`. The 2023-to-present resource was last modified at `2026-11-28T16:42:36.480536` and contained 314,914 rows across its covered years. Its description says these are initial incident details, excludes some records, and describes a prior records-system transition. An incident row should not be called a crime without examining its category.

Observed 2026 quality:

| Check | Result |
|---|---:|
| Records | 76,491 |
| Unique incident-number strings | 76,491 |
| Plausible Boston-area coordinate pairs | 67,589, or 88.36% |
| Null latitude and longitude | 8,902, or 11.64% |
| Newest occurrence timestamp as exported | November 26, 2026, 02:45:00+00 |
| Newest occurrence with plausible coordinates | October 28, 2026, 00:45:00+00 |
| November records | 5,625 |
| November records with coordinates | 0 |
| October 29 through November 28 records | 6,427 |
| Coordinates in that last group | 0 |

Only two of the 6,671 records dated on or after October 28 had plausible coordinates. The cause of this break is unverified. It should not be described as an announced permanent policy change without an official explanation.

All 6,427 records dated October 29 or later retained nonblank street-name strings. They contained 1,815 distinct street strings and 761 distinct reporting-area values, including missing values. Ten lacked a reporting area. These fields preserve some corridor or area context, but do not identify the position along a long street. Placing each incident at a street midpoint or reporting-area centroid would manufacture precision. Such a point must not be treated as a real incident location when assigning costs to adjacent blocks.

The schema includes offense code and description, district, reporting area, shooting flag, occurrence date, day, hour and street. It has no explicit indoor/outdoor indicator, pedestrian exposure denominator or separate per-record publication timestamp in the inspected export. The `+00` timestamp suffix was preserved in the evidence. Its interpretation against Boston local occurrence time was not independently verified, so hour-based night routing needs a further check.

The largest 2026 categories included `SICK ASSIST` with 8,644 rows and `INVESTIGATE PERSON` with 8,325. Shoplifting, lost property and vehicle incidents also appear. Counting every row as danger to a passing pedestrian would conflate different phenomena. Even an assault description does not establish a random outdoor attack. No pedestrian-specific risk model has been calibrated here.

Historical point coordinates could support exploratory spatial analysis, with category selection, reporting-bias review, location checks and uncertainty. Their decimal precision is not proof of physical accuracy. The snapshot has 11,950 distinct coordinate pairs for 67,589 geolocated 2026 rows, and some coordinates repeat heavily. Repetition alone does not establish whether a location is a real cluster, a shared address, a facility, or a geocoding default.

**Assessment:** recent enough to follow reported incident activity in broad terms. Insufficient recent point precision for current block-by-block crime penalties. It also cannot supply a personal probability of harm from incident counts alone.

Boston itself cautions that its police data may be preliminary and subject to change. [Boston Police data overview](https://www.boston.gov/departments/analytics-team/data-boston-police-department)

## 2. Lighting: mapped fixtures and outage reports, limited operating evidence

Two different lighting inventories were inspected. Their scopes and dates differ, so subtracting their counts would not measure missing or removed lights.

| Source | Actual records and fields | What remains unknown |
|---|---|---|
| [Legacy Streetlight Locations](https://data.boston.gov/dataset/streetlight-locations) | 74,065 rows. Geometry, ID, type, latitude and longitude. PDDL catalog license. Resource files last modified in 2016. | Observation date, whether a lamp exists now, whether it works, brightness and sidewalk coverage. |
| [Cartegraph StreetLights](https://gis.boston.gov/arcgis/rest/services/PWD/Cartegraph_PWD_readonly/MapServer/1) | 71,019 points. Bulb, wattage, lumens, installation/retirement, ownership and inspection fields are exposed. | Current operational status and pedestrian illumination. Public service metadata does not establish a clear reuse license. |

In the newer inventory, `currentinspectiondate` is null in every record. `lumens` is populated in four records, or 0.006%. Wattage is populated in 65,630, or 92.4%, but consumption is not illumination. The bulb-type values include 36 `No Light Here`, two `Negative`, 2,947 `Unknown`, 2,417 empty strings, and one null. Count and validity checks must precede any coverage estimate.

Record-edit timestamps look recent but do not represent physical inspection. One maximum edit timestamp, November 29 at 01:14:45Z, fell after the recorded November 28 at 21:05Z retrieval time. Its meaning remains unresolved. It must not be used as proof of current fixture status.

Even complete lumen values would not establish light falling on a sidewalk without fixture direction, height, spacing, obstruction and operating information. The inspected public schema did not expose a verified current on/off or pedestrian illuminance field. Boston describes smart LED upgrades, but that announcement does not establish an available public telemetry API. [City lighting-upgrade announcement](https://content.boston.gov/news/mayor-michelle-wu-announces-record-year-street-lighting-upgrades-citywide)

Recent 311 reports add evidence of reported outages. In the new system, the `Street Light Outage` category contained **4,178 cases opened in 2026**, with 4,166 plausible coordinates. Of those cases, 1,213 were marked `In progress`. In the October 29 through November 28 window, there were **648 outage reports**, with **470 marked In progress**. The newest was opened November 28. These counts describe requests, not unique broken lamps. Multiple cases can concern the same issue, and a case can describe more than one light. [311 datastore](https://data.boston.gov/api/3/action/datastore_search?resource_id=254adca6-64ab-4c5c-9fc0-a6da622be185)

**Assessment:** fixture presence is an inventory signal. Recent unresolved outage reports can supply a bounded reported-problem penalty after deduplication and location matching. Neither no complaint nor a mapped lamp establishes that a path is well lit. A stronger label needs a current night audit or a maintained operational source.

## 3. Sidewalks, ramps and road surfaces: useful detail, aged observations

Boston exposes more than road centerlines. There are polygon and point records with side-of-street, width, material, slope and condition information. Their observation ages matter.

| Dataset | Actual content | Age and quality findings |
|---|---|---|
| [Legacy sidewalk inventory](https://data.boston.gov/dataset/sidewalk-inventory) | PDDL catalog license. The associated GIS inventory contains 24,727 polygons. | Catalog says completed in 2014. A November 2026 file refresh does not establish a new survey. Date fields include placeholders and end in 2012 and 2015, depending on field. |
| [Sidewalk condition](https://gis.boston.gov/arcgis/rest/services/PWD/Pavement_sidewalk_condition/MapServer/2) | 23,389 polygons. Width, material, side, segment ID, damage and SCI fields. SCI_2023 populated in 23,376. | Latest explicit inspection March 29, 2024. Only 46.28% have an explicit inspectdate. inspect_year is 2019 for 13,558 records, 2022 for 1,881, 2023 for 7,840, 2024 for 100, and null for 10. One SCI value is 180 and needs review. |
| [Ramp and crossing condition](https://gis.boston.gov/arcgis/rest/services/PWD/Pavement_sidewalk_condition/MapServer/0) | 25,365 ramp points. Slopes, landing, warning-panel, crosswalk and condition fields. | Latest inspection July 30, 2024. Historic compliance flags cannot establish current passability or accessibility. |
| [Road pavement condition](https://gis.boston.gov/arcgis/rest/services/PWD/Pavement_sidewalk_condition/MapServer/3) | 5,223 line records. PCI, inspection-year and other condition fields. | Inspection-year values span 2016 to 2024. Explicit date fields differ, so their relationship needs interpretation. Road pavement condition does not establish sidewalk quality. |

SCI describes sidewalk area in good condition, rather than a calibrated personal safety score. The City gives the example that SCI 75 implies 25% damage. The condition service also contains a field named `todayspci`, but the audit found no documentation establishing that this represents a new physical observation. [City sidewalk-condition explanation](https://content.boston.gov/zh-hans/node/11562631)

The newer sidewalk layer's `obstructions` field is entirely null. That cannot mean every sidewalk is unobstructed. The older and newer inventories have different counts and must be matched by identifiers and geometry before drawing coverage conclusions. Newer GIS service metadata did not establish a clear reuse license.

Recent reports add more current, incomplete observations. Selected new-system categories show:

| Category | Cases opened in 2026 | Latest opening | Last-30-day cases | Last-30-day In progress |
|---|---:|---|---:|---:|
| Sidewalk Repair | 3,304 | November 28 | 470 | 337 |
| Illegally Blocked Sidewalk | 2,218 | November 28 | 314 | 48 |
| Crosswalk Maintenance | 92 | November 27 | 26 | 24 |
| Pothole | 2,693 | November 28 | 296 | 109 |

Every listed case had plausible coordinates. This remains a location plausibility test, not confirmation that the issue was pinned to the correct walking edge. Snow and ice reports exist in the legacy categories, but old open winter cases are not evidence of ice today. Transient issues need much shorter useful lifetimes than structural damage.

**Assessment:** useful for selecting corridors to inspect and identifying reported problems. Insufficient for automatically asserting continuous clear, accessible sidewalks across the city. Prefer sidewalk-specific observations over road PCI when choosing a pedestrian path.

## 4. The 311 transition and closure semantics must be handled explicitly

Both 311 resources and the catalog were updated November 28. The new-system resource contained 98,912 total rows, while the legacy 2026 resource contained 191,730. These resources have different schemas and service-transition dates. They should not be joined or added blindly.

The City's [transition guide](https://docs.google.com/document/d/e/2PACX-1vQ9ExKIGyrLJeyVUO92qNw0Cbj5m6Sz2IAATdBgYiAGW69Wuv7dk10PHUPR7UdawGt_e89q9VhxH-I0/pub) records Street Lighting moving October 21, 2025, Highways June 24, 2026, and Signs/Signals/Pavement Markings September 30, 2026. It also explains the new closure categories. The [catalog](https://data.boston.gov/dataset/311-service-requests) documents a 2026 omission problem that it says was fixed August 25.

The new schema contains case ID, opening and closing dates, service/topic, department/team, status, closure reason/comments, address, coordinates and photo fields. In the selected 14,408 cases opened in 2026, the submitted-photo and closed-photo fields were all empty. The presence of a column does not ensure usable photographs.

Closed cases can have closure reasons `Resolved`, `Noted` or `Transitioned`. For sidewalk repair, 271 cases had a Transitioned reason and 188 a Noted reason. A pipeline must inspect reason and comments rather than declare every closed hazard repaired. An old case marked open may also be stale or represented elsewhere after a transition. Deduplicate and reconcile before applying costs.

The [November 2026 BOS:311 update](https://search.boston.gov/news/city-boston-upgrades-bos311-app-streamline-services-residents) describes improved location pinning. It does not establish a measured error bound for the historical export. No complaint also cannot establish absence of a problem, because reporting coverage is not uniform or exhaustive.

## 5. Construction data is another candidate, not an automatic closure layer

The [Active Work Zones catalog](https://data.boston.gov/dataset/public-works-active-work-zones) was refreshed November 28 and assigns PDDL. Its [datastore](https://data.boston.gov/api/3/action/datastore_search?resource_id=36fcf981-e414-4891-93ea-f5905cec46fc) contained 726 rows. Fields include street, address range, intersection/from/to descriptions, work schedule, construction notes, expiration and estimated completion, plates, and status. There are no native point or line geometry fields in the inspected schema.

Estimated completion was populated in 619 records, and 559 of those dates were earlier than the audit date. That does not prove the sites are finished or active. The field is an estimate, and per-record last verification was not available. Some status values need cleaning. Match address ranges and inspect notes before interpreting effects on pedestrian access. A permitted work zone does not necessarily close a sidewalk.

Public Works describes the report as updated on weekdays, with after-hours emergency work appearing the next workday. A separately linked downloadable PDF was dated March 2020, demonstrating why a page link alone cannot establish freshness. [Public Works report description](https://content.boston.gov/departments/public-works)

## 6. Proposed pilot areas contain assets, but route coverage is unmeasured

Independent rectangular queries near the proposed stations found these records:

| Station area | Lighting points | Sidewalk-condition polygons | Ramp points |
|---|---:|---:|---:|
| Park Street | 1,005 | 196 | 189 |
| Government Center | 916 | 231 | 232 |
| Copley | 731 | 157 | 199 |

Each rectangle spans approximately 660 by 670 metres. Park Street and Government Center boxes overlap. These are presence checks, not route coverage percentages, sums of unique physical assets, or on-site verification. No current OSM walking graph was matched against these layers in this audit.

The next field work should inspect the actual sidewalk sides, crossings, lamp coverage and temporary works along a few candidate corridors. Record dates, source, confidence and expiry with each observation. The first usable area should be bounded by verified coverage, rather than by the whole city boundary.

## 7. How familiarity and multiple routes would work

This is a proposal, not implemented behavior or a safety model validated by this audit.

First enforce legal walking access, confirmed closures and any required accessibility constraints. Familiarity must never restore a prohibited or blocked edge. Associate evidence with the correct sidewalk side and crossing, preserving location uncertainty instead of snapping everything to the nearest road centerline.

Keep the inputs separate:

- **Physical evidence:** dated inspections, reported outages or defects, verified crossings and current pilot checks.
- **Crime evidence:** category, location resolution, age and uncertainty. With this snapshot, current block-level influence remains disabled rather than treating absent coordinates as low crime.
- **Familiarity:** a personal preference for known areas or corridors. Start with declared places or streets. Repeated travel would require an explicit opt-in design. Time in Boston can be a weak initial prior, but is not evidence of knowing every street.

A conceptual segment cost is travel time plus nonnegative physical, usable crime-evidence and unfamiliarity penalties. Make penalties proportional to traversed distance or time where appropriate, so splitting one street into more graph edges does not change its score. Exclude invalid edges first. Store confidence separately from the score. Unknown conditions must remain labeled unknown, with a consistent treatment across candidate routes.

When the traveler has no known streets, familiarity cannot distinguish alternatives. Do not invent knowledge from days in the city. Use the other supported objectives and show that the familiarity preference is not yet informative.

An illustrative route comparison, with invented penalty values expressed in travel-time-equivalent units:

| Hypothetical route | Travel minutes | Physical penalty | Unfamiliarity penalty for a traveler who knows C | Total with both penalties |
|---|---:|---:|---:|---:|
| A: shortest | 18 | 5 | 6 | 29 |
| B: better supported physical conditions | 21 | 1 | 3 | 25 |
| C: known corridor | 22 | 2 | 0 | 24 |

The fastest objective selects A. Travel plus physical evidence selects B, with cost 22 versus A's 23 and C's 24. Adding this traveler's familiarity preference selects C, with total 24. The physical penalty for C stays 2. Familiarity changes the preference, not the measured condition of C. Crime comparisons are omitted from this example because the current source failed the point-location requirement.

These numbers are a demonstration of mechanics, not calibrated weights, Boston travel estimates, measured route conditions or reductions in harm. A card could explain an extra four minutes to use a known corridor. It must not translate a cost of 24 into a safety percentage.

To obtain multiple routes, generate candidates under the fastest, physical-evidence and familiarity objectives on a controllable walking graph. Then compare them, remove near-duplicates, enforce a stated detour limit and show one to three meaningfully different valid choices. Identical or invalid alternatives should not be presented to fill three cards. If only one valid corridor exists, return one with an explanation.

The prior [routing inspection](routing-technology-inspection.md) demonstrated street-cost changes in Valhalla, but also observed that its built-in alternatives disappeared with departure-time routing. A possible design is to request one valid route for each cost profile and deduplicate, instead of relying on built-in alternatives. Multiple time-aware profile searches and their access behavior still need a separate technical check. They have not been tested in this data audit.

Do source-to-edge matching and hazard deduplication outside individual route requests, using a suitable spatial index. Do not compare every street against every incident for every trip. For a fixed static graph with nonnegative costs, binary-heap Dijkstra has O((V + E) log V) time and O(V + E) storage including the graph, where V is the number of graph nodes and E is the number of edges. A fixed small number of objectives multiplies search work by that number. Time-dependent routing requires additional validity assumptions, including arrival-time behavior, and no production latency or memory benchmark has been run. The audit aggregation uses linear passes over retrieved records, apart from bounded sorting of summaries and file hashing.

## 8. Data rights and the next decision

The incident, 311, legacy light, legacy sidewalk and work-zone CKAN catalogs explicitly identify PDDL. The richer newer Cartegraph and condition services expose blank license information in the inspected metadata. Public query access alone does not establish the applicable commercial reuse and derived-product terms. Trace rights to those specific layers before choosing them for the product.

A different older [Infrastructure/OpenData lighting layer](https://gis.boston.gov/arcgis/rest/services/Infrastructure/OpenData/MapServer/11) contains a planning-only notice restricting redistribution and copying. That notice was inspected without downloading its raw features. Do not apply it automatically to separately licensed datasets or assume an OpenData service name removes it.

The evidence supports a **small verified environmental and familiarity pilot** as a proposal. It does not support launching a citywide current crime-based safety score from this export. Before implementation, choose a few actual journeys, inspect their corridor conditions by day and night, resolve data rights for the chosen sources, and agree what unknown data will mean in route comparisons. The user has not yet approved implementation or final crime inclusion.

## Reproduction and evidence limits

The CKAN metadata API uses `/api/3/action/package_show?id=...`. Schema and data were read with `/api/3/action/datastore_search?resource_id=...`. The crime requests used `filters={"YEAR":"2026"}`, `sort=_id`, `limit=32000`, offsets 0/32000/64000, and the projected fields OCCURRED_ON_DATE, YEAR, Lat, Long, REPORTING_AREA, OFFENSE_DESCRIPTION, INCIDENT_NUMBER and STREET. Parameters must be URL encoded. The full crime schema was inspected separately.

311 category filters and response totals are retained in the local evidence. The new selected categories were Street Light Outage, Street Light Other, Street Light Knockdown, Street Light Electrical Safety, Park Light Outage, Sidewalk Repair, Illegally Blocked Sidewalk, Crosswalk Maintenance and Pothole. Last 30 days means October 29 through November 28 inclusive by exported opening-date labels. This is a calendar window, not a verified local-time rolling 720-hour interval.

The local `crime-audit.json`, `311-audit.json`, `work-zones-audit.json` and `lighting/findings.md` record aggregates and methods. Crime page SHA256 digests are `89030894b3795f310275864c915c5fd8635a6cfb89715e742cbeef7a373c35e3`, `ffe63f87176862b94bb98e3c660176aef83edc91555afe6ea50046ae64f0e86d`, and `4c4bcffda7bb1a922c8c05aa2fbe73d740a136229f4c964bdc5e183105571ec4` in offset order. Source services can change after this audit. No field accuracy, model safety, pedestrian exposure, routing completeness or production performance is established by these counts.

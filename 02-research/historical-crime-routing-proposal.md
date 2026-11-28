# Historical crime in the proposed Boston MVP

Research and proposal date: November 28, 2026. No application implementation has started. The scoring examples below are invented demonstrations, not measured Boston routes or approved production weights.

## Recommendation

**Yes. Older geolocated crime records could be useful as a bounded historical-pattern input.** The recent loss of coordinates does not make the older observations useless. The MVP could show how filtered incident history influences a route preference, while making its cutoff and uncertainty visible. It should not present this as a current personal probability of harm.

This refines the [earlier data audit](boston-street-data-audit.md). That audit identified an inability to locate the newest incidents precisely. This proposal considers dated historical evidence as a different input. It does not restore missing current locations or settle the user's final MVP decision.

## 1. The usable history is substantial

I retrieved all records for 2023, 2024 and 2025 from Boston's official public incident datastore and combined their quality checks with the already audited 2026 snapshot. Each year was retrieved in three pages. Matching page totals and unique incident-number strings were checked. Coordinates were tested against a broad Boston-area bounding rectangle, not surveyed against real locations.

| Occurrence year | Incident records | Plausible coordinates | Share |
|---|---:|---:|---:|
| 2023 | 78,065 | 73,811 | 94.55% |
| 2024 | 79,145 | 75,303 | 95.15% |
| 2025 | 81,213 | 77,547 | 95.49% |
| 2026, partial | 76,491 | 67,589 | 88.36% |
| Total | 314,914 | 294,250 | 93.44% |

The newest geolocated occurrence in the snapshot is October 28, 2026 at 00:45:00+00. All 6,427 records dated October 29 onward lack coordinates. A candidate historical model should initially stop at October 27, excluding the visibly incomplete transition day, and still report that coverage is incomplete before that cutoff. The exact reliable cutoff and location error need validation.

There are 2,616 geolocated records labeled ROBBERY across the four year slices: 735 in 2023, 714 in 2024, 633 in 2025 and 534 in partial 2026. That is a more relevant candidate subset than pooling all 294,250 located records, but the export's generic robbery label does not distinguish street, commercial and residential contexts. A robbery-only baseline is an experiment, not a verified measure of pedestrian victimization.

The export also contains medical assists, investigation activity, shoplifting, lost property and vehicle incidents. Do not count all police records as danger. Retain incident identifiers for deduplication, but do not remove distinct incidents simply because they share coordinates. Repeated coordinates can reflect real repeat events or location defaults, requiring review. Identical identifiers are unique in this snapshot, which does not prove that every underlying event appears only once under different reports.

Sources: [Boston incident catalog](https://data.boston.gov/dataset/crime-incident-reports-august-2015-to-date-source-new-system), [metadata](https://data.boston.gov/api/3/action/package_show?id=crime-incident-reports-august-2015-to-date-source-new-system), and [datastore](https://data.boston.gov/api/3/action/datastore_search?resource_id=b973d8cb-eeb2-4e7e-99da-c92938efc9c0). The catalog identifies PDDL. Annual counts are this audit's calculations from the retrieved records.

## 2. Why historical patterns are worth testing

A Boston study of robbery during 1980-2008 found substantial concentration at particular street segments and intersections. Roughly 8% of those places accounted for 66% of street robberies across its study period. It supports investigating local history instead of assigning one label to a whole neighborhood. Its observation period ended in 2008, and the accessible publisher material does not establish a 2026 forecast or safer pedestrian routes. Full article access was restricted. [Braga, Hureau and Papachristos, 2011](https://journals.sagepub.com/doi/10.1177/0022427810384137)

A newer Boston study found that shooting concentration at repeat microplaces declined during 2007-2021. This warns against treating old hotspots as permanent. Its repeat indicator uses the full study period, including future events, so it is descriptive rather than a prospective navigation test. The abstract and Results disagree on exact percentages, so this proposal uses only their consistent qualitative finding. [Shareef and colleagues, 2025](https://link.springer.com/article/10.1186/s40621-025-00572-2)

The practical inference is to test whether past patterns remain useful in later Boston periods. Neither paper validates a crime cost, a familiarity adjustment, an acceptable data gap, or an individual safety percentage for this product.

## 3. Proposed combined model

Use a controllable walking graph, as discussed in the [technology inspection](routing-technology-inspection.md). Keep four evidence/preference layers distinct. Before scoring, remove paths with confirmed prohibited access, closures, impassability or unmet required accessibility constraints. A verified acute hazard, such as exposed live wiring blocking a path, also requires exclusion. A preference weight must never restore an invalid path.

| Layer | Proposed contribution | Evidence boundary |
|---|---|---|
| Historical crime patterns | A bounded penalty for traversing areas with more selected, dated reported incidents. Use an auditable category mapping and geographic uncertainty. | Reported counts lack a pedestrian exposure denominator. No current points are available after the observed cutoff. |
| Lighting | At night, consider checked illumination and recent unresolved outage reports. Mapped fixtures provide inventory context with lower confidence. | Mapped lights do not establish working lights or actual sidewalk brightness. No complaint does not establish good illumination. |
| Street and crossing conditions | Consider dated sidewalk/ramp observations and recent reported damage, obstruction or construction. Match the correct sidewalk side and crossing. | Old survey flags and a closed service case do not establish present passability. Road pavement scores do not substitute for sidewalk condition. |
| Personal familiarity | Add a navigation-uncertainty penalty for streets the traveler does not know. Known corridors reduce that contribution. | Familiarity leaves the underlying crime, lighting, damage and access evidence unchanged. |

The conceptual route cost is:

`travel time + historical-pattern penalty + lighting penalty + street-condition penalty + unfamiliarity penalty`

Weights express route preferences, not empirical probabilities. Keep all terms nonnegative. Integrate local intensity over traversed time or distance and cap contributions locally, so the same street does not gain a different score merely because its graph representation has more edges. Avoid ranking routes by average condition alone, which can hide longer exposure and detours.

Keep data confidence and source age beside the score. Do not multiply missing evidence by zero and then label the result safe. Where local evidence is too weak, show unknown or use a broader comparable baseline with explicit uncertainty. The pilot needs verified corridors, rather than a blanket promise for all of Boston.

### A simple historical layer to evaluate

Start by comparing an unweighted, category-filtered history against a recency-weighted version. A **24-month window and six-month half-life** are proposed experiment settings, not validated defaults. Compare other windows only if temporal validation shows a reason. No complex learned model is required to establish the first baseline.

With that illustrative decay, an incident six months old has half the weight of a recent one, and an incident one year old has one quarter. A one-month-old incident would retain about 89%. This explains why losing the newest month does not erase all useful history. It also leaves the system blind to new local changes during that missing month.

Age incidents against the actual query date, not against a stale source cutoff that would make them look artificially recent. Separately track the coordinate gap. If that gap exceeds what validation supports, disable the local historical preference or show it only as context. A declining count caused by missing new observations must not be presented as improving safety.

Use spatial aggregation or smoothing at a resolution justified by location quality and sample support. A provisional 100-200 metre corridor neighborhood could be compared during evaluation, but is not a measured location error or a selected routing resolution. Do not draw sharp safe/unsafe boundaries from a single event or move missing incidents to artificial street midpoints. Sparse areas need a cautious baseline and visible uncertainty, rather than a zero-risk label.

Robbery and serious-violence categories should be evaluated separately. The current generic labels lack verified outdoor context. Exclude medical assists, investigation-only activity and irrelevant property categories from the first candidate crime layer. Resolve code/description variants before pooling years. Do not infer risk from race, nationality, neighborhood demographics or the traveler's background.

### Lighting and street evidence need different lifetimes

The [data audit](boston-street-data-audit.md) found 71,019 newer lighting records, zero populated inspection dates and four populated lumen values. The 23,389 sidewalk-condition polygons had inspection-year values mostly from 2019-2023. Those layers can guide verification, but cannot establish current conditions alone.

Recent 311 reports are another input. The inspected last-30-day window contained 648 street-light outage reports and 470 sidewalk-repair reports. Request status, closure reason and comments must be reconciled, because Noted and Transitioned do not mean a verified repair. Repeated reports should not multiply one defect indefinitely.

A confirmed closure is an access constraint. A recent outage is reported maintenance evidence. An old pavement score is a historical condition observation. They must not share one expiry rule. Temporary snow or an obstruction should lose relevance much faster than a structural survey, with the precise lifetimes tested against field observations. Unresolved or stale cases retain uncertainty rather than becoming automatic permanent exclusions.

### Familiarity is local and personal

Let a traveler mark known areas, destinations or corridors first. Time in the city can be a weak initial prior, but cannot establish knowledge of a particular block. Repeated journeys could later improve familiarity with opt-in consent. Continuous location history is not required for the first MVP proposal.

A newcomer who knows no streets receives no invented familiarity distinctions. A resident can still be unfamiliar with a destination. The personalized route score changes when genuine local familiarity differs. The underlying historical incident layer and physical observations remain the same for both travelers.

## 4. What multiple routes would show

The following is a hypothetical nighttime example. All paths are assumed valid. Lighting and condition values are invented to illustrate mechanics, not derived from the actual Boston inventories. The traveler knows C best. The detour allowance is five minutes above the 18-minute fastest path for this example only.

One travel minute counts as one score unit. Other columns are illustrative equivalent-cost penalties that affect ranking, not actual trip duration.

| Route | Travel minutes | Historical crime | Lighting | Street condition | Unfamiliarity | Balanced total |
|---|---:|---:|---:|---:|---:|---:|
| A, direct | 18 | 5 | 4 | 2 | 5 | 34 |
| B, lower combined evidence penalties | 21 | 2 | 1 | 1 | 2 | 27 |
| C, known corridor | 22 | 3 | 2 | 1 | 0 | 28 |

- **Fastest:** A, at 18 minutes, with the evidence tradeoffs shown.
- **Balanced evidence:** B, at 21 minutes, because its total under the illustrative weights is lowest.
- **Prefer familiar streets:** C, at 22 minutes. Tripling the unfamiliarity weight gives totals A 44, B 31 and C 28. C's historical, lighting and condition values remain unchanged.

The cards should explain an extra three or four minutes, which evidence differs, which streets are known, and the dates/confidence of each component. A historical label could read: "Uses fewer areas with selected reported incidents in the covered history. Geolocated data ends October 27, 2026." That is a description of the model, not proof that the route is safer. Avoid percentages such as 30% safer.

Generate a candidate under each objective using its street costs, rather than only reranking a few fastest routes. Deduplicate overlapping candidates and keep the same legal and access constraints. If only one or two valid distinct routes exist within the detour limit, show that number. The prior inspection found a Valhalla built-in alternative limitation with departure-time routing. Separate time-aware searches by objective are a proposed approach and remain untested here.

## 5. How the proposed MVP would be evaluated

These are proposed validation tasks for an MVP the user chooses to pursue. Source checks and model experiments would precede broad safety claims. They have not been completed, and application implementation still waits for the user's review of the proposed scope.

1. **Location and category checks:** inspect repeated/default coordinates, wrong-side matches, category changes and spatial missingness. Verify source/time semantics before night-specific filtering. Define the accepted source cutoff and public-space limitations.
2. **Chronological historical test:** train only on earlier records, select parameters on a later validation slice, and evaluate on an untouched later slice. For example, use 2023-2024 development, early 2025 validation and late 2025 testing, then repeat over seasons. Simulate a 30- and 60-day coordinate gap at each test date. Exclude future occurrences when generating a score. Because the export lacks per-record publication dates, this retrospective test cannot establish exactly what was available on each historical day. Late reports and revisions remain a possible source of hindsight. A later prospective check with dated source snapshots is needed to test actual information availability.
3. **Compare meaningful baselines:** compare no crime preference, simple historical counts and recency weighting at matched spatial coverage or explicit travel costs. Report category-specific missingness, later-event concentration, ranking stability and detour sensitivity. Better incident-count ranking does not establish lower pedestrian risk.
4. **Check actual journeys:** inspect a few station-to-campus corridors by day and night. Verify that lighting, defects, crossings and closures match route explanations. Evaluate acceptable detours and whether familiarity preferences help navigation. Resolve rights for the selected richer GIS layers.
5. **Review the results:** decide whether the historical layer is sufficiently useful to retain as an experimental preference, show as context only, or exclude. Refine detour and familiarity controls using the results. Do not convert forecast-count performance into a personal safety percentage.

A primary forecasting study illustrates the need for separate training, validation and test periods, but its UK residential-burglary results do not establish Boston pedestrian performance or the decay settings proposed above. [Rosser and colleagues, 2017](https://link.springer.com/article/10.1007/s10940-016-9321-x)

## Evidence and limits

Local evidence is under `C:/Users/Dell/codex-task-artifacts/navigation-historical-crime-proposal-2026-11-28/`. `historical-quality-audit.json` records per-year counts, selected category counts, monthly coordinate coverage and page hashes. `research-background.md` distinguishes the primary literature's results from this proposal. Raw records remain outside the public repository.

The newly retrieved years contain 238,423 records, with 226,661 plausible coordinate pairs. Alongside the previously audited 2026 pages, totals match the resource's 314,914 records. Page totals and unique identifiers were checked. Geographic plausibility is not physical accuracy. No street graph was matched, crime model fitted, forecast backtest run, field route checked, calibrated safety weight chosen or victimization reduction demonstrated. The source's public incident labels do not establish street-only victimization or pedestrian exposure. The current retrospective export is not a record of historical publication availability.

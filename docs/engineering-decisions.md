# Engineering decision register

This register distinguishes the founder's instructions from implementation choices. It is the audit trail for the first local inspector. Entries are dated November 28, 2026 unless amended. Research hypotheses are not recorded as measured safety findings.

## Founder decisions and requirements

| ID | Decision or requirement | Evidence from the conversation |
|---|---|---|
| U01 | A new public repository in the founder's account. | The founder selected a new public repository and initially deferred implementation. |
| U02 | Route calculation must respond to safety-related evidence and local familiarity. | Historical crime, lighting, street conditions, time in the city and knowing an area were explicitly discussed. |
| U03 | One combined recommended route per trip for this first MVP. Alternatives follow later. | Explicit response: "One combined recommended route." |
| U04 | Real source data and an inspectable graph. | The founder asked where map data comes from and required visual verification and correction. |
| U05 | First public case: Central Square, Cambridge, to the nearest legal Boston-side Esplanade entrance. | Cambridge and nearest Esplanade entrance were explicitly confirmed. |
| U06 | Second local case: a supplied Cambridge River Street address to the nearest verified Irish pub. | The exact residential origin is retained locally, not published. |
| U07 | Do not bias results to match the founder's expectations. | The founder described expected conditions but explicitly said not to be biased and to show the real result. |
| U08 | Build the proposed local browser inspector. | The founder said "Sounds good, go ahead" after the interactive inspector was described. This supersedes the prior implementation hold. |
| U09 | Document code, actual engineering decisions, first case and detailed commits for future inspection. | Explicit instruction in the implementation authorization. |
| U10 | Remove the blanket Central Square-to-Esplanade evening hold for now. | After the rule was explained, the founder instructed: "well remove that rule for now". Evening inspection routing now proceeds through the existing objective. |

The founder suggested A* and asked to be corrected if another algorithm fits better. That is an algorithm preference, not approval of untested performance, a particular engine, source resolution, cost coefficients or a safety guarantee.

## Implementation choices made by the assistant

| ID | Choice | Reason and limitation |
|---|---|---|
| E01 | Reuse the clean checkout on a feature branch, `feat/local-route-inspector`. | Preserve research and expose cohesive implementation commits without working directly on main. |
| E02 | Python3.12 standard-library local service and vanilla browser JavaScript, with pinned Leaflet assets. | Small inspectable prototype, no framework/cloud/database setup. These choices were not dictated by the founder. |
| E03 | Implement a bounded OSM pedestrian graph and A* reference implementation for the inspector. | Enables exact edge-cost/provenance inspection before production engine selection. Valhalla/GraphHopper remain later integration candidates. This is not a complete global OSM router. |
| E04 | Common immutable evidence plus a per-request familiarity view. | Profiles cannot overwrite source evidence or another request. A* uses a geometric lower bound and Dijkstra independently checks its cost. |
| E05 | Snapshot sources locally, retaining URL, retrieval time, SHA256, license and observation limitations. | Live sources change. Rebuild from cached snapshots by default. Raw records and residential case outputs stay in ignored `.local/`. |
| E06 | Cambridge crime is aggregated to its real reporting-area polygons. | All117non-null area codes match polygons. Coordinates are centroids, so they must not appear as incident pins. No Cambridge data is extended into Boston. |
| E07 | Experimental fixed coefficients: historical0.40, lighting0.15, surface0.25, familiarity0.20, above physical time. | Declared before case evaluation. These express prototype preferences, not calibrated harm probabilities. Unknown historical coverage uses a visible neutral prior. |
| E08 | Lighting distance is a weak inventory-support proxy, explicitly labeled. | Asset presence does not establish operation. Missing/incomplete inventory remains uncertain. The map exposes source ownership and ages. |
| E09 | Current sidewalk condition remains unknown where no verified machine-readable grade exists. | OSM surface cues may affect an explicitly labeled surface penalty. Undefined city GRADE values and planned construction must not become invented current condition scores. |
| E10 | Frozen day/evening query context, conservative conditional-access filtering, no exact independent detour-budget guarantee. | Keeps the first search model valid. Timed generalized preferences and strict resource-constrained optimization remain separate work. |
| E11 | Known corridors are marked explicitly. Empty familiarity stays inactive. | Residence duration alone does not establish street knowledge. Profile edits are local. |
| E12 | Graph plus walkable-surface inspection layers, without a free-space triangulated navmesh. | The approved inspector can use actual footpath connectivity. Inferring walkability across open polygons would require additional validated barriers/access data. |
| E13 | Use the Geofabrik PBF snapshot with pinned pyosmium4.3.2 as an import-only tool after Overpass failed. | The first endpoint returned406 and the mirror timed out. A maintained PBF parser is preferable to inventing a binary decoder. The local service remains standard-library-only. |
| E14 | Historical: default to day and hold an evening park-destination query. The blanket hold is superseded by U10. | The assistant initially interpreted the published walk-through exception conservatively. The founder explicitly removed that case-wide gate. Hours/access information remains visible while evening routing is enabled. |
| E15 | Subdivide source segments longer than 20 metres along their original geometry before attaching evidence. | A 587-metre bridge segment exposed midpoint spillover across the Cambridge coverage boundary. Derived sampling nodes retain source way/pair identities and never create connections between crossing ways. Twenty-metre sampling does not give area-level crime twenty-metre accuracy. |
| E16 | Select ground-path entries, including connected ramp/bridge ground ends, rather than a bridge deck's overlap with the park polygon. Anchor identified entries to their actual edge. | A two-dimensional park boundary alone cannot establish access from an elevated deck. Exact source identities prevent snapping to another disconnected level. Field access still needs confirmation. |
| E17 | Serve only a completed, hash-consistent local build. Isolate browser QA review state. | A final local completion marker detects mixed products after an interrupted build. Residential product hashes stay local. QA flags and familiarity never enter the founder's saved profile. |
| E18 | Validate staged source content and keep accepted-source receipts before any rebuild. | Empty JSON is not zero crime. Count/schema/ID/PBF validation must precede promotion. Exact original timestamps are preserved when supported, otherwise remain unknown for reviewed legacy snapshots. The DCR inventory was refreshed to the graph's full bounding box after a mismatch was detected. |
| E19 | Exclude credential/purpose-restricted through travel and roads with separately mapped sidewalks. | Foot-specific precedence applies to both nodes and ways. Permit, destination, customer, employee and unsupported timed restrictions cannot silently become public shortcuts. Explicit mapped crossings remain available. |
| E20 | Retain observations by graph revision and commit local state only after successful persistence. | Revision identity includes source and importer semantics. Old notes remain readable with their original IDs. Familiarity is inactive on a new graph. Monotonic revisions protect browser state from older responses. |
| E21 | Export bounded graph/source layers and complete selected-edge evidence. | Independent inspection needs geometry, direction, IDs and raw associations. Viewport caps remain explicit. These downloads stay local and can include private viewed geometry. |
| E22 | Disable external basemap tiles before private viewport movement, with explicit optional opt-in. | Tile requests disclose the viewed area and client IP. The local graph remains available and keeps OSM attribution. This does not change the routing objective. |
| E23 | Bind edge selections and note confirmations to their actual request context. | Delayed responses must not reopen a closed panel or attach actions to a newer selected segment. Browser checks deliberately reorder these responses. |

Implementation discoveries and amendments belong in `docs/development-log.md`, with tests and commit references. None of these choices is a finding that either test journey is safer.

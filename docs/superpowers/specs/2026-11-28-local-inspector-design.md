# Local route and evidence inspector

The founder approved implementation of the browser inspector described in the conversation. The authoritative decisions and attribution are in `docs/engineering-decisions.md`. This document narrows that approved scope into a buildable first case, rather than expanding the startup specification.

## Outcome

Serve a loopback browser app showing real OSM walking geometry and Cambridge/DCR source layers. Switch between the public Central Square to Esplanade case and a local residential-origin pub case. Show one combined route, physical time/distance, evidence coverage, source dates and per-edge cost contributions. Permit source inspection, exports, local familiarity marking and local issue flags. No cloud service, account, production deployment, continuous tracking or alternative-route UI.

## Interfaces and files

The Python package `inspector` contains geometry/index helpers, OSM graph import and shortest-path search, evidence preparation, source acquisition/build, and a loopback HTTP service. Browser files live under `web`. Source snapshots and generated artifacts live under ignored `.local/raw` and `.local/built`. Public `data/source-manifest.json` records checksums and counts without residential locations or raw incident records.

The graph uses directed edge IDs and actual OSM node identities. It retains parallel edges and pedestrian-specific access. No geometric intersection or nearby lamp creates a walkable connection. Edges preserve source way IDs and tags. Endpoint snapping and any unmodeled connector distance must be disclosed. Conditional/private/prohibited paths follow a documented conservative filter.

Every public module/function has a purpose/contract docstring or JSDoc. Nontrivial math, missing-data policy and approximations have explanatory comments. File-level documentation identifies inputs, outputs, evidence limits and reproducible commands. Avoid comments that merely repeat assignment syntax.

## Source and model contract

Actual sources: bounded OSM data, Cambridge117police-area polygons, historical incident records, city/park/non-city light inventories, DCR bounded assets, sidewalk polygons and centerlines, and address points for local endpoint lookup. Exclude malformed/non-area sidewalk geometries from polygon operations and report counts. Cache response data and verify hashes before a cached build. Source failures must be explicit and must not replace a valid snapshot with an empty response.

Cambridge incident categories for the first experiment are Street Robbery, Aggravated Assault and Larceny from Person. Aggregate by report date over a24-month window with180-day half-life. Label the use of report dates, broad assault context and lack of pedestrian exposure. Historical intensity is area-based, not a precise incident-location estimate. Outside Cambridge coverage is unknown, not crime-free.

Cost is physical seconds multiplied by one plus nonnegative weighted historical, lighting-inventory, mapped-surface and unfamiliarity terms. Fixed coefficients are recorded in the decision register and exposed in the UI. They are experimental. Keep actual ETA separate. Inventory support is not illuminance. Undefined city grades do not become condition scores. Raw planned construction is context, not an automatic closure. Personal familiarity can reduce only its own additional penalty.

A* uses a consistent geometric lower bound given the speed/cost floor. An independent Dijkstra execution verifies modeled optimal cost on the same frozen graph. Both retain edge identity and no-path behavior. Day/evening is a frozen scenario, not a claim of exact arrival-time-dependent optimization. Unsupported constraints and missing evidence are visible.

## Browser contract

Desktop: restrained map workbench with a compact case/scenario panel, map, layer controls and selected-feature/evidence drawer. Mobile: map plus accessible collapsible panels without horizontal overflow. The map works as a graph inspector even if external basemap tiles fail. Preserve map attribution and external source links. Use text or patterns alongside colors.

Layers: route, graph edges/nodes, light inventories, crime reporting areas, and sidewalk geometry. Selecting an edge shows IDs, source links, physical length/time, feature match details, uncertainty and cost contributions. Crime is shown as reporting areas. Fixture markers must not be labeled working. Unknowns stay explicit. The two trips use the same model/scenario unless the user changes them.

Actions: fit route, change case/scenario, toggle layers, inspect edge, mark/unmark familiarity, record a local issue, download graph/route/evidence exports, and inspect source manifest. Persist familiarity and flags locally without sending them to external services. CSV output must prevent spreadsheet formula interpretation of untrusted values.

## Endpoint and case contract

Use a supported public Central Square start, clearly documented. Select the nearest supported Boston-side Esplanade entrance by physical walking distance before preference routing. Do not invent a BU Bridge ramp or walk across water. Pub choice is nearest by walking distance among independently verified candidates, with catalog completeness limitations disclosed. Source conflicts remain documented. The exact second-case origin and its route outputs stay out of public Git history.

The public first-case report includes the actual selected endpoint, source snapshot identities, graph counts, time/distance/cost breakdown, A*/Dijkstra comparison and limitations. It must report the computed outcome even if it disagrees with the founder's hypothesis. Review flags are observations pending correction, not automatic edits to authoritative source data.

## Completion evidence

Meaningful algorithm/data/API tests, live source build audit, desktop/mobile browser interactions and screenshots, a fresh whole-change review, detailed commits and a running local URL. Existing research stays available. Local source snapshots remain inspectable. Full ground accuracy, current illumination, calibrated personal risk and production scaling remain unverified.

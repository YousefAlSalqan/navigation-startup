# Features proposed in the white paper

Source: *A Conversational, Objective-Switchable Navigation System*, technical design v0.2, Boston prototype, August 15, 2026. Source SHA256: `127FB6602BBD9FC3DDBEA731B1E1884C6488D7C88076C4887BD74D50981ADE29`.

These are proposals in the paper, not evidence that the features are built or work. Section references below refer to the paper. Research findings and recommended changes appear in the [evaluation](startup-evaluation.md).

The product lets someone describe the journey they want, adjusts route priorities to their context, and helps them orient themselves outdoors and inside transit stations. A separate feature helps someone organize a move between jurisdictions.

## 1 Routing and travel modes

| ID | Proposed capability | Paper sections |
| --- | --- | --- |
| F01 | Change routing objectives at request time, rather than use one fixed definition of the best route. | 1, 3 |
| F02 | Balance travel time, measured environmental properties, scenery, and physical effort. Each edge stores multiple attributes. | 3.1-3.2 |
| F03 | Offer five presets: balanced, safety-oriented, scenic run, fastest, and easy or accessible. The paper calls the second preset “Safest”. | 3.3 |
| F04 | Support walking, running, cycling, and transit, with connections between pedestrian and transit networks. | 3, 11.3 |
| F05 | Accept destinations by place name, coordinates, or category, plus current, named, or camera-derived origins. | 11.3 |
| F06 | Accept departure times, distance targets, duration limits, route shapes, and constraints such as avoiding stairs, unlit segments, major roads, or unpaved surfaces. | 11.3 |
| F07 | Preserve sidewalks, crossings, stairs, alleys, and mode-transfer points in the graph. | 3.1 |
| F08 | Explain route tradeoffs with computed distances, durations, environmental attributes, and comparisons against a time-oriented baseline. | 4.4, 11.6 |
| F09 | Support rerouting and a potential later offline city routing mode. | 2, 14.1 |

The starting preset weights are hypotheses. They are not learned values or established user preferences.

| Preset | Time | Safety term | Scenery | Effort |
| --- | ---: | ---: | ---: | ---: |
| Balanced | 0.55 | 0.35 | 0.05 | 0.05 |
| “Safest” | 0.20 | 0.70 | 0.05 | 0.05 |
| Scenic run | 0.10 | 0.20 | 0.55 | 0.15 |
| Fastest | 0.90 | 0.05 | 0.00 | 0.05 |
| Easy or accessible | 0.35 | 0.25 | 0.05 | 0.35 |

## 2 Environmental and incident information

| ID | Proposed capability | Paper sections |
| --- | --- | --- |
| F10 | Prefer environmental evidence such as sidewalks, lighting, crossings, traffic exposure, active frontage, enclosure, and pedestrian crash information. | 4.2 |
| F11 | Add a capped minority contribution from selected reported incidents, separated by time band and weighted by recency. | 4.1, 4.6 |
| F12 | Filter incident types, missing coordinates, and suspicious police-facility geocodes before constructing a smoothed surface. | 4.1 |
| F13 | Derive separate day and night environmental scores. | 4.3, 5 |
| F14 | Describe measured route properties without promising that a route prevents harm or proving individual risk reduction. | 4.4-4.6 |
| F15 | Audit demographic disparities in generated routes and disable the incident contribution if the release criterion fails. | 4.6 |
| F16 | Keep neighborhood risk maps and neighborhood avoidance language out of the user interface. | 4.6 |
| F17 | Treat missing edge scores as unknown, using an explicit fallback instead of assuming zero danger. | 13.2 |

The paper itself acknowledges that incident counts lack a pedestrian exposure denominator. Its proposed safety scores are not validated probabilities of an assault or injury.

## 3 Routing after dark

| ID | Proposed capability | Paper sections |
| --- | --- | --- |
| F18 | Change preferences after dark. Lighting and active frontage become more prominent, while isolation and enclosure receive penalties. | 5.1 |
| F19 | Exclude specified unlit service alleys, closed park interiors, unlit underpasses, isolated cut-throughs, and roads without sidewalks above a speed threshold. | 5.2 |
| F20 | Prefer suitable main streets conditionally, withdrawing that preference where the incident surface crosses a threshold. | 5.3 |
| F21 | Compute darkness from solar position and civil twilight, with a gradual transition rather than a fixed clock hour. | 5.4 |
| F22 | Evaluate darkness along the expected journey, so later sections can use night rules when a walk begins before dusk. | 5.4 |
| F23 | Let people override the time threshold and automatic routing choice. | 5.4, 8.3 |
| F24 | Check network connectivity under night exclusions and define a fallback when constraints leave no route. | 16 |

The evaluation challenges the paper's proposed reduction of the traffic penalty after dark, its treatment of unknown lighting, and the circumstances in which hard constraints may be relaxed.

## 4 Scenery and route discovery

| ID | Proposed capability | Paper sections |
| --- | --- | --- |
| F25 | Score vegetation and tree canopy, water proximity, park access, open views, surface, traffic, quietness, and geotagged-photo attention. | 6.1 |
| F26 | Start aesthetic scoring with a vision-language model. Investigate a model trained on scenic ratings and later collect local pairwise preferences. | 6.2 |
| F27 | Use permitted crowdsourced imagery and self-captured images, with coverage and licensing checks. | 6.3 |
| F28 | Penalize repeated edges within a route. | 6.4 |
| F29 | Offer novelty across sessions by mildly penalizing recently traversed edges, with personal history retained on the device. | 6.4, 14.3 |

## 5 Runs and rides of a requested length

| ID | Proposed capability | Paper sections |
| --- | --- | --- |
| F30 | Generate a loop from the current or selected origin without requiring a destination. | 7 |
| F31 | Aim for a requested distance, initially within about 5%, while limiting repetition and respecting admissibility rules. | 7.1 |
| F32 | Return three distinct choices, such as river, park, and neighborhood routes, with a proposed overlap ceiling of about 30%. | 7.3 |
| F33 | Support closed loops, out-and-back routes, and distance-constrained point-to-point runs. | 7.4 |
| F34 | Respect hills, duration, surface, and other expressed preferences. | 7, 11.4 |
| F35 | Start with anchor-based loops and later assess a search over multiple anchors. | 7.2 |
| F36 | Learn from which alternatives people start, complete, abandon, or choose between. | 6.2, 13.4, 15 |

## 6 Personalization

| ID | Proposed capability | Paper sections |
| --- | --- | --- |
| F37 | Declare home bases such as home, work, and a gym, using radii or drawn regions. | 8.1 |
| F38 | Learn familiar territory from repeated traversals with decay over time. | 8.1 |
| F39 | Adjust objective weights using darkness, familiarity, travel mode, explicit preferences, and optionally trip purpose. | 8.2 |
| F40 | Keep adjustments deterministic and bounded. Explicit preferences take precedence within supported limits. | 8.2 |
| F41 | Announce material changes, show their time cost, and offer a one-tap reversal. | 8.3 |
| F42 | Save named profiles such as commute, evening walk, and long run. | 8.4 |
| F43 | Avoid inferring gender, age, vulnerability, or whether someone is alone. Do not use safety-mode selections for advertising. | 8.4 |

## 7 Camera orientation and positioning

| ID | Proposed capability | Paper sections |
| --- | --- | --- |
| F44 | Recover outdoor position and heading by matching camera observations against a georegistered reference map, aided by a coarse satellite prior. | 9.1-9.2 |
| F45 | Combine image retrieval, local feature matching, a geometric pose solution, and confidence checks. | 9.2 |
| F46 | Build and maintain a reference corpus from permitted sources and local capture, beginning with a tightly bounded area. | 9.2, 9.4-9.5 |
| F47 | Track relative motion between fixes using visual-inertial odometry and relocalize when needed. | 9.3 |
| F48 | Admit coverage gaps, fall back to satellite positioning, and ask a disambiguating question when confidence is insufficient. | 2.1, 9.4 |
| F49 | Measure heading, calibration, daylight, night, and rain performance separately. | 15.3 |

Outdoor metric pose estimation and coarse station recognition are separate capabilities in the paper. The first needs a reference reconstruction. The second can begin with a much smaller labeled image set.

## 8 Station and transit guidance

| ID | Proposed capability | Paper sections |
| --- | --- | --- |
| F50 | Show the line, branch, destination headsign, alighting stop, transfer, and exit information from transit data and verified supporting information. | 10.2 |
| F51 | Make destination and branch tokens prominent, using the operator's colors and a visual presentation recognizable beside physical signs. | 10.4 |
| F52 | Tell passengers to let nonmatching branch trains pass. | 10.6 |
| F53 | Show a stop countdown and the named stop where the passenger should leave the train. | 10.4 |
| F54 | Preserve the local-language destination token even when surrounding instructions use the passenger's language. | 10.5 |
| F55 | Include exit or street names and accessible station paths where the data supports them. | 10.2, 10.4 |
| F56 | Optionally show a simplified station layout or 3D view for level and platform understanding. | 10.4 |
| F57 | Identify the likely station from the last position before signal loss, elapsed time, and user confirmation. | 10.3 |
| F58 | Later add coarse station and level image retrieval, line-livery recognition, and optional text recognition as confirmation cues. | 10.3 |
| F59 | Keep the full journey plan on the device before going underground and support guidance during a connection loss. | 14.1 |

The paper's claims that feeds supply every needed sign, that trip headsigns exactly match all station signs, and that incumbents consistently omit useful destination information are assessed separately. The initial software scope must also address disruptions and uncertain journey progress, which the paper does not specify sufficiently.

## 9 Conversation and voice

| ID | Proposed capability | Paper sections |
| --- | --- | --- |
| F60 | Convert natural-language requests into a typed, validated intent. Ask a clarification when a request is underspecified. | 11.1, 11.3-11.4 |
| F61 | Use an embedding-based intent tier, a small on-device model, and a cloud model for harder requests. | 11.2 |
| F62 | Start routing speculatively from an early interpretation, then discard or replace the result when later validation disagrees. | 11.2 |
| F63 | Clamp objective changes and enforce the intent schema through constrained decoding. | 11.3 |
| F64 | Keep route computation and factual transit instructions outside the language model. Use templates and validate generated place names. | 2.2, 11.5 |
| F65 | Query structured route data for comparisons. Use retrieval of cited documents for the separate relocation briefing. | 11.6 |
| F66 | In a later live mode, accept speech, support interruption, speak mainly at decision points, and display every spoken instruction on screen. | 11.7 |
| F67 | Duty-cycle camera work, sampling tracking frames at a lower rate and capturing higher-resolution frames when needed. | 11.7, 16 |

## 10 Relocation between jurisdictions

| ID | Proposed capability | Paper sections |
| --- | --- | --- |
| F68 | Produce a personalized briefing for a move between two jurisdictions, showing meaningful differences rather than an encyclopedia. | 12.1-12.2 |
| F69 | Cover practical setup such as transit passes, banking documents, tax identifiers, healthcare, renting, and bringing children, pets, or vehicles. | 12.1, 12.4 |
| F70 | Order tasks by dependencies, deadlines, duration, and urgency. Identify blockers, parallel tasks, and alternative paths around dependency problems. | 12.3 |
| F71 | Gather documents needed by multiple tasks into a predeparture checklist. | 12.3 |
| F72 | Personalize by nationality, employment or study status, household, arrival date, duration, and ties retained in the origin country. | 12.4 |
| F73 | Distinguish official rules, institution-specific requirements, and clearly labeled reported experiences. | 12.5 |
| F74 | Attach official citations, retrieval dates, applicable years, and field-level freshness information. | 12.5-12.7 |
| F75 | Monitor source changes and require human review of material changes to rates, document lists, and deadlines. | 12.7 |
| F76 | Decline personalized professional determinations, tax-liability calculations, and regulated advice requests outside the intended informational scope. | 12.8 |
| F77 | Start with version-controlled jurisdiction profiles and a task graph for one origin-destination corridor. | 12.6, 17 |

The paper calls the task structure a directed acyclic graph while also discussing deadlocks. The evaluation explains why cycles need detection and explicit resolution before scheduling.

## 11 Data and privacy capabilities

| ID | Proposed capability | Paper sections |
| --- | --- | --- |
| F78 | Ingest OSM, MBTA GTFS, environmental datasets, selected incident data, elevation, and permitted imagery with appropriate provenance. | 13 |
| F79 | Infer sidewalk, greenery, enclosure, and lighting-pole attributes from imagery. Explore propagating labels to uncovered edges. | 13.3 |
| F80 | Learn routing preferences from comparisons and consented behavior, potentially using inverse reinforcement learning later. | 13.4 |
| F81 | Extract image descriptors on the device and avoid retaining or routinely transmitting raw frames. Treat descriptors as sensitive. | 14.3 |
| F82 | Keep familiarity and traversal history on the device. Send only needed derived parameters to routing services. | 8.4, 14.3 |
| F83 | Process localization requests ephemerally, minimize telemetry, and protect bystanders through on-device face and plate handling when images must be transmitted. | 14.3 |
| F84 | Track battery use and use device inference where practical. | 14, 16 |

## 12 Original build sequence and success measures

These are the paper's proposed phases and estimates, not a new implementation commitment.

| Phase | Original scope | Stated effort | Original stop or failure condition |
| --- | --- | --- | --- |
| 0 | Prove route quality using Boston graph, environmental and incident attributes, scenery, night rules, and text chat. | 5-7 weeks | Blind preference below 55%. |
| 1 | Context policy, familiar areas, notifications, overrides, profiles. | 2-3 weeks | Most automatic changes reversed or notifications considered intrusive. |
| 2 | Distinct running loops and preference collection. | 3-4 weeks | All options rejected more than half the time or unacceptable detours. |
| 3 | Transit tokens and offline journey guidance without a camera. | 3-4 weeks | No improvement in Green Line branch choice. |
| 4 | Intent cascade, constrained parsing, speculative execution, instruction checks. | 4-5 weeks | Early tier handles under half of queries or schema validity below 99%. |
| 5 | Outdoor reference map and single-image positioning. | 8-12 weeks | Recall below 60% at the stated pose threshold or unresolved false confidence. |
| 6 | Coarse station recognition and fallback questions. | 5-7 weeks | Station identification below 90% including fallback. |
| 7 | Live tracking and speech. | 6-8 weeks | Battery use makes a 30-minute session impractical. |
| 8 | One relocation corridor, separate track. | 8-10 weeks | Factual accuracy below 97% or practitioner rejection of task ordering. |

Other proposed evaluation targets include safety-route detour at most 1.25, scenic detour at most 1.6, objective-score uplift of at least 30%, head-to-head preference above 60%, zero night-rule violations, daylight camera recall of at least 80% at 5 meters and 10 degrees, and median heading error below 5 degrees. Acceptance, completion, override rates, offline completeness, exact guidance tokens, and source freshness are also tracked.

The paper's minimum-demo estimate is 6-8 weeks without a camera. Its full phase estimates sum to **44-60 person-weeks** if treated as sequential effort, or **36-50 weeks for phases 0-7** before adding the separate relocation track. Parallel staffing could change elapsed time. No independent estimate or benchmark validates these figures.

## Features suggested by this research rather than established in the paper

The proposed narrower project adds an institutional distribution test, verified journey packs, explicit offline freshness states, operational handling of service changes, and measured support-cost outcomes. These are recommendations for discussion. They are not features the paper demonstrated, and none has been implemented.

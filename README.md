# Navigation startup research

Walking through a new city can feel confusing, even with a map.<br>
This research explores a guide that could consider which streets you know and what they're like to walk on.<br>
One idea is to show an unfamiliar shortcut next to a route that follows streets you already know.

This project examines a Boston navigation startup based on *A Conversational, Objective-Switchable Navigation System*, white paper v0.2, dated August 15, 2026.

**Current requirements: safety-aware walking routes, a distinct interface, and street preferences influenced by the user's familiarity.** The current decision is to inspect routing technologies before selecting an implementation. Station guidance remains a proposed part of the Boston MVP.

This repository contains research and proposed scope. Implementation has not started.

## Read in this order

1. [All proposed features](02-research/feature-inventory.md). A section-by-section reminder of the paper, including supporting capabilities and original evaluation targets.
2. [Startup evaluation](02-research/startup-evaluation.md). Competition, demand, market scenarios, technical corrections, business models, risks, and the recommendation.
3. [Routing technology inspection](02-research/routing-technology-inspection.md). Multiple-route limits, personal street costs, release-pinned source inspection, and three synthetic live API observations. The market report's [source register](02-research/sources.md) is also available.
4. [Proposed project idea](01-project/project-brief.md). A narrower customer, problem, initial scope, and expansion conditions.
5. [Validation plan](03-validation/validation-plan.md). Interviews, field comparisons, paid-pilot tests, and decision gates before software development.

The later [Boston street-data audit](02-research/boston-street-data-audit.md) inspects actual crime, lighting, sidewalk, ramp, pavement, 311 and work-zone records. It also shows a proposed familiarity and multiple-route comparison without implementing the product.

The [historical crime proposal](02-research/historical-crime-routing-proposal.md) checks 2023-2026 coordinate coverage and explains how a bounded historical layer could combine with lighting, street conditions and familiarity. It includes a hypothetical three-route example and a proposed validation plan. Implementation has not started.

The focused [routing algorithm note](02-research/routing-algorithm-note.md) compares A* and Dijkstra, proposes the pedestrian graph and cost model, and explains multiple-route, time-dependent and hard-detour constraints. It precedes a full product specification.

The [Cambridge and Esplanade source preflight](02-research/cambridge-source-preflight.md) identifies real map and evidence sources for the founder's local test cases. Cambridge crime locations are approximate, and source ownership and observation dates constrain the proposed graph inspection prototype. Graph construction and implementation remain unstarted.

## Research status

Research date: November 28, 2026. Vendor descriptions establish advertised features, not independently measured performance. Prices vary by country and purchase channel. Market calculations distinguish published counts from assumptions.

The original white paper is an internal working draft supplied for analysis. Its DOCX and extracted text remain outside this public repository. The [feature inventory](02-research/feature-inventory.md) identifies the source and its digest.

The assessment includes an inspection of the public MBTA GTFS feed published November 27, 2026. The [feed audit](02-research/mbta-feed-audit.md) records its identity, counts, method, and limits. No field navigation test, customer interview, paid pilot, or product benchmark has been completed.

The later routing inspection includes three low-volume synthetic requests to the public Valhalla demo. They tested alternatives, a street-cost overlay, and departure-time awareness. They do not validate safety, profile quality, or a production deployment.

The November 28 street-data audit found a current crime feed with missing coordinates for all November incidents, recent 311 maintenance reports, mapped lighting assets without verified operating status, and aged condition observations. These findings constrain the proposed pilot and do not establish current street-level safety.

Related prior work: [Safety_Routing_Algorithm](https://github.com/YousefAlSalqan/Safety_Routing_Algorithm). That repository was inspected only for its README and file listing. Its implementation has not been audited or changed by this research.

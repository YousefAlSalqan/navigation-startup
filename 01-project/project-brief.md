# Proposed project idea

**Current proposed MVP: safety-aware walking routes, a distinct guidance interface, and assistance in selected Boston stations.** The founder has also required street preferences influenced by user familiarity. Start within a small Boston launch area and test newcomer journeys. Treat the broader navigation vision as a set of expansion options.

Status: proposed direction for discussion. Implementation has not started. This document does not select a permanent brand, application framework, cloud provider, or software delivery date.

The [routing technology inspection](../02-research/routing-technology-inspection.md) records the later requirements, provider restrictions, release-pinned evidence, and three synthetic live API observations. Reported-crime inclusion, familiarity inputs, acceptable extra travel, and time-dependent behavior remain open decisions.

The later [Boston street-data audit](../02-research/boston-street-data-audit.md) inspects the actual public sources. Recent incident coordinates are absent, while 311 reports provide current reported maintenance problems and physical inventories provide aged or incomplete condition evidence. A small verified environmental and familiarity pilot is a proposal for discussion. Current block-level crime influence needs better location evidence. Implementation and final crime inclusion remain undecided.

## The problem

A newcomer can have a valid trip itinerary and still choose the wrong station entrance, platform, branch train, transfer passage, or exit. The useful intervention occurs at that decision point. It shows the exact cue to look for, explains the next action, and helps recover when the traveler is uncertain.

Existing products already provide substantial help. The hypothesis to test is that carefully verified, station-specific guidance measurably improves first-time journey completion beyond the best available incumbent. A larger destination label alone is unlikely to support a company.

The walking component should generate routes using environmental evidence and a bounded personal familiarity cost. Street attributes and access rules remain independent of whether the user knows an area. Time in the city is a possible initial preference signal, not proof of familiarity with individual streets. The routing and interface must explain measurable tradeoffs without claiming a demonstrated reduction in harm.

## First user and first buyer

The proposed initial user is a visiting or international student unfamiliar with Boston transit. This is a research choice, not a validated customer segment.

The proposed buyer is a university team responsible for newcomer orientation or international student experience. That team would distribute the guide before arrival or during orientation. University transport teams, employers, accommodation providers, and visitor organizations are later alternatives if interviews reveal stronger demand.

A recurring institutional cohort could support recurring revenue even though an individual needs newcomer guidance for only a short period. This depends on the institution having a budget, a measurable problem, and a reason to buy instead of sending free map links.

## The first experience to test

1. Open a partner-provided journey link or enter a destination within the launch area. Compare routes under the supported environmental and familiarity preferences, with extra travel and data confidence visible.
2. At a station decision point, see one short action and the local sign or branch cue to match. Keep the official destination token when translating the surrounding explanation.
3. Confirm a recognizable landmark or station state when location is uncertain. Offer a clear recovery path when the expected cue is missing.
4. Continue viewing the saved journey after losing connectivity. Distinguish cached instructions from live service information.
5. Report completion or a specific confusing step. The partner sees aggregate outcomes without receiving personal movement history.

For the first controlled comparison, use **Park Street, Government Center, and Copley**. Their live feed records support pathway and sign-based investigation, while Copley's directional entrances provide a useful case beyond choosing a Green Line branch. Exact test journeys require an on-site audit and current service checks. These station names do not imply a verified public route recommendation.

Airport-to-campus journeys are a later acquisition and distribution test. The first field comparison should stay small enough to inspect every decision point.

## What the pilot must prove

The main user outcome is completing the supported walking and station journey successfully. For station decisions, record wrong entrances, wrong platforms, wrong branches, recovery time, requests for help, and facilitator rescue. Compare against the strongest incumbent for the same task, not a deliberately weak baseline.

For walking routes, test whether the selected costs produce valid and meaningfully different journeys, whether explanations match the actual attributes, and whether users accept the extra travel. The existing validation document covers the station experiment. A separate walking comparison and data-quality study must be specified before claiming the combined product is validated.

The buyer outcome is a reduction in a problem the institution values, such as orientation support work or repeat travel-help requests. Measure the current burden before proposing a subscription. A written willingness to distribute is useful evidence. A paid pilot and later renewal are stronger evidence.

## Boundaries of the proposed first product

Include bounded walking-route generation, environmental and familiarity preferences, a distinct route-comparison interface, verified station steps, destination and branch cues, offline reading of supported journey material, freshness, recovery prompts, and aggregate pilot outcomes. Keep critical instructions deterministic and traceable to source records or checked observations.

Evaluate a lightweight mobile web experience for distribution first. Test offline behavior on actual target phones before relying on it. If required behavior cannot be delivered reliably, choose a mobile application after the experiment identifies the specific need. This is a proposed implementation decision, not permission to start development.

Full-city route optimization, continuous location history, scenic loops, camera positioning, live voice, 3D station rendering, and jurisdiction briefings remain outside the first scope. Reported-crime inclusion remains undecided. Feature definitions remain in the [complete inventory](../02-research/feature-inventory.md).

## Data and operations

Use MBTA schedule data, pathways, signage fields, service alerts, and facility information, supplemented by a small human verification record. Every checked step needs a source, verification date, applicable station state, and a defined response to conflicts or closure notices.

The November 27 feed snapshot supports feasibility, not field correctness. In particular, `trip_headsign`, `platform_name`, and `signposted_as` answer different questions. A journey may require several cues before the train's own destination becomes relevant.

Closed paths, prohibited access, and known unavailable facilities must not be silently restored to obtain a route. Missing accessibility evidence must remain unknown. The pilot must not be marketed as independent navigation for blind travelers or as a guarantee of a safe or accessible journey.

Manual observation, institutional approval, data rights, and filming or surveying permissions must be resolved for the chosen method. The researcher has not assumed that the founder is physically present in Boston or has secured an on-site verifier.

## Business model hypothesis

Test an institutional license with an initial setup component reflecting route verification. A **$2,000-$5,000 paid pilot** and a **$5,000-$15,000 annual renewal discussion** are price experiments, not observed willingness to pay or market benchmarks. Offer less expensive discovery work only if it still tests an identified budget and purchase decision.

The economic question is whether recurring revenue exceeds support, route maintenance, sales effort, and partner-specific customization. See the [evaluation](../02-research/startup-evaluation.md) for scenarios and the [validation plan](../03-validation/validation-plan.md) for evidence required before committing.

## Possible advantage if the pilot works

The potential advantage is a maintained record of confusing decision points, verified recovery instructions, measured newcomer outcomes, and a distribution channel that reaches travelers before they need help. A sign-shaped interface, an LLM parser, or ordinary public transit data is readily copied.

Exclusive institutional relationships are not assumed. Users must remain free to use other maps. The product needs to earn its distribution through a measurable benefit.

## Expansion conditions

Expand station coverage only after maintaining the initial routes proves affordable. Add a second institution before adding a second city. Test a second city before claiming that the operating model scales internationally.

Add a camera only if field evidence shows that manual confirmation leaves a meaningful unresolved orientation problem. Compare an existing positioning service against building a corpus before committing to either. Expand environmental routing coverage only after data completeness, route quality, and maintenance cost support the larger area.

Treat scenic running and relocation briefings as separate business decisions. They require their own customer, distribution, payment, and quality evidence.

## Decisions left for discussion

The next decisions concern the combined walking and station scope, familiarity inputs, time behavior, and acceptable extra travel. Field access, recruitment, founder time, budget, and buyer relationships remain unknown. The technology inspection supplies a routing selection gate, while the validation plan supplies the earlier station study. No product code should be started before the user reviews and chooses the MVP description.

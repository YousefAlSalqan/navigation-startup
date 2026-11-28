# MBTA feed inspection

The public transit feed supports a small station guidance experiment. These counts establish data availability, not complete or physically correct navigation.

## Snapshot identity

Source: [MBTA GTFS ZIP](https://cdn.mbta.com/MBTA_GTFS.zip). Retrieved November 28, 2026.

Feed version: `Fall 2026, 2026-11-27T21:14:36+00:00, version D`.

Declared service range: November 20 through December 12, 2026.

Archive size: 19,260,088 bytes.

SHA256: `10b653ec53ade63049ec8606451edc4a864c2216a8e3f76fc5c59d907909faf2`.

The raw archive is not included in this repository. The source URL changes as MBTA publishes updates. A later download must not be assumed to reproduce this snapshot. Retain the stated version and digest when comparing results.

## Observed counts

| Item | Count |
| --- | ---: |
| `stops.txt` records | 10,332 |
| Stops with `location_type=1` | 275 |
| `pathways.txt` records | 9,431 |
| Parent stations touched by pathway endpoints | 98 |
| Pathways with nonblank `signposted_as` | 7,437 |
| Pathways with nonblank `facility_id` | 672 |

The signposted share is 78.86% of pathway records. The 275 parent records include different kinds of facilities. The 98/275 ratio is not a subway coverage percentage.

| Station | Parent ID | Entrance or exit nodes | Boarding nodes | Pathways touching station | With sign text |
| --- | --- | ---: | ---: | ---: | ---: |
| Park Street | `place-pktrm` | 9 | 8 | 514 | 464 |
| Government Center | `place-gover` | 1 | 5 | 125 | 107 |
| Downtown Crossing | `place-dwnxg` | 11 | 4 | 387 | 338 |
| Copley | `place-coecl` | 3 | 2 | 31 | 27 |
| Airport | `place-aport` | 2 | 7 | 114 | 98 |
| South Station | `place-sstat` | 11 | 24 | 1,186 | 1,096 |
| Kenmore | `place-kencl` | 3 | 5 | 111 | 92 |

An entrance or exit count uses `location_type=2` and therefore includes exit-only locations. Boarding nodes are records with `location_type=0`, including different services where present. The table does not count only rail platforms.

## Method

Read `feed_info.txt`, `stops.txt`, `pathways.txt`, `routes.txt`, and `trips.txt` with a CSV parser. Resolve each node to its direct parent station where provided. Count a pathway as touching a selected station if either endpoint belongs to that station. Count signage and facility references only when their fields contain non-whitespace text.

Cross-station pathways can touch two stations and appear in both station subtotals. A directed link and its reverse can be separate records. The subtotals must not be summed into a count of unique physical corridors.

A supplemental directed reachability check followed pathway edges, adding a reverse edge only when `is_bidirectional=1`. It ignored facility outages, fares, operating hours, service calendars, and mobility constraints. Several exit-side nodes had no outgoing path to a boarding node. This can be intentional and was not classified as an error. Copley entrances reached one of its two recorded boarding nodes in this unrestricted topology, reinforcing the need for direction-aware entrance guidance.

The inspection also listed Green Line trip headsigns across the feed's full service range. It did not resolve a particular travel date, trip, destination, prediction, or live alert. Those lists are not current boarding instructions.

## What this changes

The paper's proposed destination-token display can use more than trip headsigns. Station pathway signage already offers richer decision-point cues. The next research step is to compare these records with physical signs and an incumbent's actual guidance for a few selected tasks.

MBTA's documentation says pathway coverage is incomplete and describes facility references and real-time destination overrides. Use both scheduled and operational sources when designing a later maintained product. [Schedule documentation](https://github.com/mbta/gtfs-documentation/blob/master/reference/gtfs.md), [real-time documentation](https://github.com/mbta/gtfs-documentation/blob/master/reference/gtfs-realtime.md), [GTFS field definitions](https://gtfs.org/documentation/schedule/reference/).

No station was walked for this report. No physical sign, accessibility path, live prediction, closure, or navigation outcome has been independently verified.

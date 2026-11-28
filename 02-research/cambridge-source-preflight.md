# Cambridge and Esplanade source preflight

November 28, 2026. Source inspection only. The user explicitly requested notice before implementation and has not authorized it. No map extract has been imported, graph or mesh generated, route calculated, application code written or safety score produced for the proposed cases.

The requested tests use Central Square, Cambridge, to the nearest legal Boston-side Charles River Esplanade entrance, and a Cambridge River Street address to the nearest verified Irish pub. The user confirmed Cambridge and the nearest legal Esplanade entrance. The exact residential test address remains outside this public research note.

## Real data sources

| Layer | Source | What is established |
|---|---|---|
| Walking network | [Geofabrik Massachusetts OSM extract](https://download.geofabrik.de/north-america/us/massachusetts.html) | A downloadable raw .osm.pbf source with OSM nodes, ways and relations. Use a dated local snapshot and preserve source identities. No extract was downloaded or imported in this preflight. |
| Cambridge pedestrian geometry | [Sidewalk centerlines](https://www.cambridgema.gov/gis/gisdatadictionary/trans/trans_sidewalkcenterlines), [sidewalk polygons](https://www.cambridgema.gov/gis/gisdatadictionary/basemap/basemap_sidewalks) | Official PDDL sources for validating geometry. Centerline metadata describes a 2010 flyover. Polygon metadata describes 2018 flyovers despite a February2026 modification. These dates do not establish current condition. |
| Cambridge historical crime | [Crime Reports xuad-73uj](https://data.cambridgema.gov/Public-Safety/Crime-Reports/xuad-73uj) | Monthly source, metadata reviewed and saved. Catalog says last data update November15,2026. Locations are approximate 100-block ranges. Latitude/longitude describe reporting-area centroids, not incident points. |
| Cambridge lighting | [City lights](https://www.cambridgema.gov/gis/gisdatadictionary/infra/infra_streetlights), [park lights](https://www.cambridgema.gov/GIS/gisdatadictionary/Infra/INFRA_ParkLights), [non-city lights](https://www.cambridgema.gov/GIS/gisdatadictionary/Infra/INFRA_StreetLightsNotCityOwned) | Separate ownership-specific PDDL inventories. City source modified October2025, park source January2018, non-city source January2016. No documented continuously current working-light or sidewalk-illuminance field. |
| State/DCR lighting | [Massachusetts DCR public service](https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/DCR/Streetlights_NoEdits_Public/FeatureServer/0) | Official owner-specific inventory candidate. Current illumination and corridor completeness are unverified. Reuse rights are unresolved. A visit-date field mentioned in the item description is absent from the inspected public schema. |
| Sidewalk condition and construction | [2026 reconstruction plan](https://www.cambridgema.gov/departments/publicworks/initiatives/fiveyearplanforsidewalkandstreetreconstruction), [River Street project](https://www.cambridgema.gov/departments/publicworks/cityprojects/2022/riverstreetreconstructionproject) | A condition assessment exists. A current authoritative machine-readable condition layer was not verified. River Street's November2026 updates describe sidewalk, curb and lighting-foundation work, so old geometry or surveys may be stale. Planned work is not proof of completed conditions. |

Boston Police and Boston asset sources from the prior audit apply only where their own coverage supports the Boston-side portions. They cannot be extended across the river to fill Cambridge gaps. Asset ownership and police reporting coverage also require care around state parkways and parks.

The Esplanade is on the Boston side and stretches from the Museum of Science to the BU Bridge. Its association describes pedestrian access and bridges, so the endpoint needs an actual supported entrance, not a generic map-label centroid or the Cambridge riverbank. [Official Esplanade directions](https://esplanade.org/the-esplanade/map-directions/)

## Proposed first build, pending the user's decision

Build a small data-and-graph inspection prototype for the two trips. Use OSM as the proposed network backbone and reconcile official geometry as supporting evidence or checked corrections. Do not blindly union overlapping centerlines or invent connections from geometric proximity. Keep bridge levels, sidewalk sides, barriers and legal access. Retain uncertainty where sources conflict.

Export graph nodes and directed edges with IDs, geometry, source references and data versions. Add a map that can toggle the network, lighting, historical crime at its supported resolution, and dated condition/construction evidence. Clicking an edge should expose its matched features, match uncertainty, source dates, missing values and individual cost contributions. This would make mistakes inspectable rather than hiding them behind one total score.

A path graph is sufficient for A*. Sidewalk and park-path polygons can be inspection layers. A literal triangulated navigation mesh is a separate option for free movement through verified walkable areas. It must exclude water, buildings and barriers and cannot be generated by assuming every open-space polygon is walkable. No such mesh has been built or selected here.

The closest pub must be established by legal walking distance among verified candidates, independently of the safety preference. The Phoenix Landing's own site gives 512 Massachusetts Avenue, but this preflight does not establish it as the nearest Irish pub. [Business source](https://www.thephoenixlanding.com/)

## Neutral comparison

Freeze the source snapshots, category selection, weights and missing-data policy before evaluating the trips. Use the same time context and familiarity treatment. Report total modeled contributions and distance/time-normalized measures, because the journeys differ in length. Shared edges must retain the same evidence under the same context.

The user's local observations are hypotheses for checking, not target labels. Do not force an Esplanade trip to score well or the River Street trip to score poorly. Retain contradictory observations, distinguish missing evidence from low danger, and record corrections with their source. Correct a source match or factual error consistently across both trips rather than tuning weights to achieve the expected ordering.

Cambridge reporting-area centroids must not become artificial incident points beside particular sidewalks. Its history can support coarse contextual analysis, with its limitations visible. It cannot establish precise victimization probability or justify an unsupported distinction between nearby edges. Likewise, mapped lamps do not prove current illumination.

Local preflight evidence and metadata are retained under `C:/Users/Dell/codex-task-artifacts/navigation-cambridge-source-preflight-2026-11-28/`. No raw residential test location, real route result or product implementation is published in this note.

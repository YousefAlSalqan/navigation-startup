# Startup evaluation of the navigation white paper

Research date: November 28, 2026.

**Verdict: TEST MORE. The paper contains worthwhile product hypotheses, but the complete suite is too broad and too weakly differentiated to justify implementation as one startup today.** The most attractive inexpensive experiment is verified station guidance for newcomers, distributed through an institution that can measure a benefit and pay. This is a recommendation to test, not proof of a venture-scale opportunity.

Start with the [complete feature inventory](feature-inventory.md) if you want the reminder before the evaluation. It records 84 proposed capabilities and supporting requirements across the paper's 18 sections.

## 1 What the paper gets right

The paper recognizes that a valid route does not always produce a successful journey. Someone can know which line to take and still face uncertainty about the entrance, platform, branch, direction, or exit. It also separates language interpretation from factual route computation, treats missing coverage as a product constraint, and discusses privacy, bias, and criteria for stopping an experiment.

Its most useful architectural instinct is to keep critical navigation instructions traceable to a routing record or verified transit fact. Its most useful product instinct is to focus on a concrete moment of confusion. Neither requires building a new visual positioning platform first.

The problem is the leap from those observations to a unified company. Scenic running, navigating an unfamiliar station, choosing street environments after dark, and completing immigration or banking setup are different jobs. They have different purchase moments, retention patterns, quality requirements, and competitors. Sharing graph terminology does not establish a shared customer or distribution channel.

The original paper is a technical proposal dated August 15, 2026. It supplies no customer interviews, observed conversion, paid contracts, measured retention, verified comparative station study, or reproducible performance benchmark. That absence limits the conclusion more than the amount of engineering detail does.

## 2 The competitive assumptions need updating

The paper's opening premise that mainstream navigation essentially optimizes travel time is too broad. It also understates existing camera orientation, offline transit assistance, route preferences, and station exit guidance.

Google announced conversational assistance during walking and cycling navigation on January 29, 2026. Its March 12 announcement added Ask Maps, a broader conversational discovery experience. These announcements do not prove that Google implements the paper's full arbitrary objective weighting, but they remove conversation itself as a distinctive entry point. [Google walking and cycling announcement](https://blog.google/products-and-platforms/products/maps/gemini-navigation-biking-walking/), [Ask Maps announcement](https://blog.google/products-and-platforms/products/maps/ask-maps-immersive-navigation/).

Citymapper advertises simple journeys, less walking, step-free alternatives, voice guidance, and routes using main roads. Its station assistance includes carriage choice and exit or transfer positioning. Transit documents offline schedule-based planning and GO guidance. A new product must beat these experiences on a defined task, not compare itself only with a blue dot on a map. [Citymapper route options](https://paris.citymapper.com/news/2589/citymapper-club-features-are-now-available-to-all), [Citymapper boarding guidance](https://content.citymapper.com/news/726/where-to-get-on-the-train), [Transit offline support](https://help.transitapp.com/article/90-does-transit-work-offline).

The indoor market is occupied too. GoodMaps offers camera-based positioning and indoor routing. Waymap has a documented Washington Metro deployment and charges institutions while keeping the rider app free. NaviLens is deployed by transport operators using physical visual markers. These businesses are evidence that institutions buy wayfinding, but they also invalidate the claim that station interiors are unclaimed territory. [GoodMaps](https://www.goodmaps.com/), [Waymap business model](https://www.waymapnav.com/faq), [WMATA deployment record](https://www.wmata.com/content/dam/wmata-com/migrated-assets/about/board/meetings/board-pdfs/upload/7-rac-report-2025-04-w-fy25-annual.pdf), [Barcelona operator deployment](https://www.tmb.cat/en/get-to-know-tmb/transport-network-improvements/other-improvements/navilens-intelligent-tags).

## 3 Competitor landscape

This compares advertised capabilities and business models. A missing claim on a website is not evidence that a feature is absent. No competitor application was field-tested for this report. Geographic coverage, phone support, accessibility, and service conditions require direct comparison before a product claim.

### Consumer navigation and public transport

| Product | Relevant overlap | Price or payer evidence | Implication for this idea |
| --- | --- | --- | --- |
| Google Maps | Walking, cycling, transit, camera-based orientation, and conversational assistance. | Consumer app baseline is free. Google's 2026 announcements document the conversational overlap. | Distribution, mapping coverage, and existing user habits make a general consumer replacement difficult. A specific outcome must justify switching. |
| Apple Maps | Walking AR using a building scan, indoor maps for selected venues, transit, cycling elevation, and avoidance of busy roads in supported areas. | Included consumer app. Coverage varies. [Apple product page](https://www.apple.com/maps/). | Camera orientation and effort-sensitive guidance already exist in major platforms. Boston station interior coverage was not verified. |
| Citymapper | Multimodal journeys, simpler routes, less walking, step-free alternatives, main-road walking options, voice, carriage and exit guidance. | Many navigation features are free. A historical official CLUB announcement quotes £1.49/month for removing ads, not a verified current worldwide price. [Route options](https://paris.citymapper.com/news/2589/citymapper-club-features-are-now-available-to-all), [step-free guidance](https://www3.citymapper.com/news/2262/step-free-routing). | One of the strongest direct benchmarks for the proposed station experience. Its curated station data is a precedent for the operational work required. |
| Transit | GO trip guidance, departure and alighting notifications, offline schedules and planning, service information. | Free core, geography-dependent Royale subscription, and agency-funded access. The company reports 220+ agency partners and 9 million monthly users on its partner page. These are vendor-reported figures. [GO](https://help.transitapp.com/article/549-how-to-use-go), [Royale](https://help.transitapp.com/article/362-royale-faq), [agency model](https://manifesto.transitapp.com/partners). | Both direct competitor and proof that institutional distribution is an established model. Offline capability alone is insufficient differentiation. |

### Running, cycling, and outdoor discovery

| Product | Relevant overlap | Price or payer evidence | Implication for this idea |
| --- | --- | --- | --- |
| Strava | Personalized generated routes by sport, distance, elevation, and surface, using activity and heatmap information. | Route generation requires a subscription. An indexed official pricing result lists U.S. $11.99/month or $79.99/year, but the opened pricing page served Australian rates. Confirm local checkout before relying on the U.S. figure. [Route documentation](https://support.strava.com/en-us/articles/15401756-how-do-community-routes-on-strava-work), [pricing](https://www.strava.com/pricing). | Direct competition for the six-mile-run scenario, with an existing activity-data advantage. The paper does not establish a reason for Strava users to subscribe again. |
| komoot | Sport-specific planning, route preferences, navigation, offline maps, and device integration. | One free region, one-time map purchases, and Premium. Exact local prices were not reliably resolved. [Plan structure](https://support.komoot.com/hc/en-us/articles/10163258809626-komoot-plans-Maps-and-Premium), [product page](https://www.komoot.com/product/). | A mature planning alternative. Do not claim it has every proposed loop feature, but do not treat objective-sensitive outdoor planning as new. |
| AllTrails | Trail discovery, custom route building, offline and advanced planning capabilities in paid tiers. | Official REI terms identify renewal prices of $35.99/year for Plus and $79.99/year for Peak, with discounted REI offers. These are offer-specific reference points. [Custom routes](https://support.alltrails.com/hc/en-gb/articles/37270479773204-How-to-create-custom-routes), [official price context](https://support.alltrails.com/hc/en-us/articles/53448489243668-The-AllTrails-partnership-with-REI). | Strong alternative for outdoor discovery. It also sets a low annual price reference for a new product with much narrower coverage. |
| Garmin | Round-trip course creation and popularity routing from its activity network on compatible devices. | Supported device ecosystem, rather than a separately verified route-only subscription. [Garmin documentation](https://support.garmin.com/en-US/?faq=LsCSM91UbF0avJvjnYuFZA). | Demonstrates that returning-to-start routing is established behavior, not a new category. |
| Footpath | Route creation, elevation, saved routes, offline maps and audio navigation. | Official page displays $24/year for Elite, alongside a dynamic price-unavailable state. Check checkout and country. [Pricing](https://footpathapp.com/pricing/), [offline capabilities](https://footpathapp.com/support/faq/). | A focused competitor with simple positioning and a modest price. A new route product needs a correspondingly clear benefit. |
| Roovr | Distance-based running and trail loop generation with exports to established fitness services. | Advertises free use. Scale, revenue, reliability, and field performance are unverified. [Roovr](https://roovr.app/). | Evidence of low-cost competition around the paper's easiest demonstration. A good loop generator can be a useful product without establishing defensibility. |

### Personal safety and environmental route information

| Product | Relevant overlap | Price or payer evidence | Implication for this idea |
| --- | --- | --- | --- |
| WalkSafe | Journey sharing, arrival checks, trusted places, community information, and route-planning tools. | Free rider app, organizational services, and documented public-sector-backed deployments. Precise commercial prices are not public in the reviewed sources. [WalkSafe](https://walksafe.io/), [Manchester deployment](https://www.manchester.gov.uk/community-safety-and-asb/walksafe). | Competes for reassurance and after-dark use. The reviewed pages do not establish that its optimization algorithm matches the paper's proposed environmental objective. |
| Safetipin | Structured audits of lighting, visibility, walkpaths, activity, and perceived safety, including nighttime data collection. | Institutional and city work is documented. A current standardized commercial price was not found. [Community and audit work](https://safetyscore.safetipin.com/community), [audit rubric](https://safetipin.com/wp-content/uploads/2024/09/Krea-safety-audits.pdf). | The environmental-data approach has prior art. The rubric is older than 18 months and is used here as historical evidence, not proof of current product coverage. |

### Indoor guidance and positioning

| Product | Relevant overlap | Price or payer evidence | Implication for this idea |
| --- | --- | --- | --- |
| GoodMaps | Indoor mapping, camera positioning, turn-by-turn guidance, voice, AR, and route options. | Institution-facing deployment model, with no usable standardized price in the reviewed pages. Submeter positioning is the vendor's claim, not a measured result of this research. [Product](https://www.goodmaps.com/), [routing documentation](https://support.goodmaps.com/migration/routing-navigation). | Direct competitor for a camera-based station or venue product. The paper's assertion that nobody owns the indoor case is untenable. |
| Waymap | Signal-independent indoor, outdoor, and underground guidance using phone sensors and mapped environments. | Free rider app. Cities, transport authorities, and building owners pay for deployment and maintenance. Its 2025 Washington deployment covered 98 rail stations. [FAQ](https://www.waymapnav.com/faq), [launch](https://www.waymapnav.com/newsroom/waymap-goes-live-in-washington-dc). | Especially strong competition for institutional station guidance. Deployment evidence is historical and does not prove accuracy for every rider or station state. |
| NaviLens | Marker-based orientation, station and vehicle identification, multilingual information, and service guidance. | Free rider applications and operator deployments. Barcelona states deployment across its bus network and all metro stations. MTA materials document thousands of installed codes. [Barcelona operator](https://www.tmb.cat/en/get-to-know-tmb/transport-network-improvements/other-improvements/navilens-intelligent-tags), [MTA rider material](https://www.mta.info/document/182851). | Different technical approach to the same physical wayfinding problem. Existing operator relationships matter as much as model capability. |
| Google ARCore Geospatial | Visual positioning combined with sensors and satellite information in supported coverage. | Developer platform. Applicable service terms and quotas need review for a concrete deployment. [Official documentation](https://developers.google.com/ar/develop/geospatial/). | A potential supplier and substitute for building outdoor positioning from scratch. It does not imply station-interior coverage. |
| Niantic Spatial | Visual positioning, geoposition, and mapped-site localization in its current VPS2 platform. | Commercial platform with deployment-specific terms. No definitive price was established. [Current VPS2 documentation](https://www.nianticspatial.com/docs/nsdk/features/vps2/). | Another supplier or competitor. Broad coverage claims need a local evaluation and must not be interpreted as verified full-pose coverage of every indoor space. |
| Immersal | Spatial mapping and visual positioning, including offline on-device localization. | Free mapping tier with capacity limits and paid plans. [SDK](https://developers.immersal.com/docs/immersal-sdk/), [pricing](https://immersal.com/pricing). | Contradicts the paper's assumption that reference-map retrieval necessarily belongs on a server in every useful deployment. Small venue maps can be a different operating regime. |

### Relocation and administrative setup

| Product | Relevant overlap | Price or payer evidence | Implication for this idea |
| --- | --- | --- | --- |
| Relocity | Employee relocation, city guides, checklists, mobile support, and human destination assistance. | Employer-facing service and software model. Standardized pricing was not established. [Relocity platform](https://www.relocity.com/), [product descriptions](https://www.relocity.com/hubfs/Relocity%20Talking%20Points_2025.pdf?hsLang=en). | A relocation briefing competes with an existing delivery channel and human support, not only with general chatbots. |
| Jobbatical | Immigration and settle-in support, documents, case management, and employer workflows. | Country- and case-dependent public pricing and quotations. Its October 2026 page reports 1,000+ companies and 17,000+ relocations. These are vendor claims. [Pricing and scope](https://www.jobbatical.com/pricing), [service terms](https://www.jobbatical.com/terms-conditions?tab=Client). | Demonstrates a paying buyer, but for higher-consequence outcomes with specialist work. A checklist alone is a narrower proposition. |

Official government and university guidance, existing orientation materials, map links, station staff, and asking another passenger are important substitutes. A startup must improve on the full workaround people use, not only on one app screen.

### Capital and distribution signals

Waymap announced a £7 million round led by TELUS in April 2024. Niantic Spatial announced $250 million in starting funding in May 2025. Via acquired Citymapper in March 2023. These dated primary announcements show that credible, financed organizations already pursue adjacent markets. They are historical facts, not current valuations or evidence of profitability. [TELUS announcement](https://www.telus.com/en/about/news-and-events/media-releases/uk-social-impact-startup-waymap-successfully-closes-funding-round-led-by-telus-for-its-indoor-navigation-technology), [Niantic launch](https://www.nianticspatial.com/en/blog/niantic-spatial-day-one), [Via acquisition](https://investors.ridewithvia.com/news/news-details/2023/Via-acquires-Citymapper-to-expand-its-end-to-end-TransitTech-solution-/default.aspx).

GoodMaps funding aggregators gave inconsistent round labels and totals. I did not verify a current financing figure from a primary source, so it is excluded. No reliable current competitor ARR, acquisition cost, margin, or retention was established in this research. Download counts, valuation estimates, and vendor testimonials should not substitute for those measures.

## 4 Is there evidence of a real problem

There is credible qualitative evidence of station confusion. A 2024 MBTA discussion describes misleading entrance wording and uncertainty about inbound versus outbound. A 2025 visitor discussion identifies transfers as confusing while other respondents say common mapping apps work well. A North Station discussion complains about platform approach directions. These are self-selected anecdotes with no representative sample or verified error rate. They justify an interview and observation program, not a demand forecast. [Wayfinding discussion](https://www.reddit.com/r/mbta/comments/1evc3yk), [visitor discussion](https://www.reddit.com/r/boston/comments/1kggqu8), [North Station discussion](https://www.reddit.com/r/mbta/comments/1h6ghl7).

The counterevidence matters. Some travelers find the system straightforward with existing maps, signage, or staff assistance. Experienced commuters may already know their route. A newcomer may stop needing extra guidance after a few trips. The business therefore needs either a recurring arrival cohort, a persistent specialized need, or a distribution relationship that keeps bringing new users.

Operator deployments of Waymap and NaviLens establish institutional willingness to procure wayfinding in some settings. They do not establish that a university will pay for this proposed Boston product or that a simpler guide will match an accessibility platform's outcomes. A broader accessibility mandate can involve requirements, liability, and procurement effort a small newcomer pilot does not satisfy.

The decisive missing evidence is a combination of three things: an observed failure that incumbents do not solve well, a meaningful improvement from the proposed guide, and a budget owner willing to pay for that improvement. None is established by the white paper.

## 5 What the live Boston data establishes

This report downloaded and inspected the public MBTA GTFS ZIP on November 28, 2026. Its feed version is **Fall 2026, 2026-11-27T21:14:36+00:00, version D**, with service dates November 20 through December 12. The archive SHA256 is `10b653ec53ade63049ec8606451edc4a864c2216a8e3f76fc5c59d907909faf2`. [Public feed](https://cdn.mbta.com/MBTA_GTFS.zip).

| Observed item | Snapshot result | Interpretation |
| --- | ---: | --- |
| Stop records | 10,332 | Includes several GTFS location types, not 10,332 stations. |
| Parent-station records | 275 | A mixed facility denominator, not a count of subway stations alone. |
| Pathway records | 9,431 | Directed logical links, not necessarily distinct physical corridors. |
| Parent stations touched by pathways | 98 | A coverage signal. It does not mean complete usable navigation at 98 stations. |
| Pathways with nonempty `signposted_as` | 7,437, or 78.86% | Sign text is already present for many recorded links. |
| Park Street pathways touching the station | 514, including 464 with sign text | Strong material for a bounded station experiment, subject to physical verification. |
| Government Center pathways touching the station | 125, including 107 with sign text | Same qualification. |
| Copley pathways touching the station | 31, including 27 with sign text | Useful for checking direction-specific entrances. |

The [audit note](mbta-feed-audit.md) records method and limits. Cross-station links can appear in more than one station's count, so those counts must not be summed as independent physical assets.

This is a better starting point than manually inventing every instruction. It is also more nuanced than the paper's three-token account. The feed includes pathway signage and platform names alongside trip destinations. At Copley, recorded sign cues include a corridor direction toward Park Street and northern stations, while a train's destination can be a different place. A useful guide needs the cue appropriate to the current decision, not one global headsign string.

MBTA's documentation explicitly says pathways do not cover every station. It also describes facility links that can be coupled with live alerts, and a real-time headsign override when a destination changes. This operational information is essential for a maintained product. [MBTA schedule documentation](https://github.com/mbta/gtfs-documentation/blob/master/reference/gtfs.md), [real-time documentation](https://github.com/mbta/gtfs-documentation/blob/master/reference/gtfs-realtime.md).

The general GTFS specification makes several relevant fields optional. A wheelchair boarding flag does not establish a continuous accessible path, and an entrance record does not guarantee that the entrance is open in both directions. The snapshot's directed topology includes exit-side nodes with no boarding reachability. That can be intentional. It is not evidence of a feed defect. [GTFS reference](https://gtfs.org/documentation/schedule/reference/).

Boston also publishes GIS layers named Sidewalk Inventory, Sidewalk Centerline, Ramp Inventory, and Street Lights. The inspected sidewalk schema includes width and inspection-related fields. This weakens the paper's assumption that sidewalk attributes must primarily be manufactured from imagery. Availability does not establish current coverage, maintenance condition, night illuminance, licensing suitability, or comparability with Cambridge. Those require a separate data audit. [Boston infrastructure service](https://gisportal.boston.gov/arcgis/rest/services/Infrastructure/OpenData/MapServer), [sidewalk layer schema](https://gisportal.boston.gov/arcgis/rest/services/Infrastructure/OpenData/MapServer/0?f=pjson).

The Boston incident portal returned a 403 during direct retrieval. The city's police-data page confirms the existence of related datasets, but the raw incident records were not audited here. Cambridge publishes a separate daily police log and data center. Boston statistics cannot simply be extended across the municipal boundary. [Boston police data](https://www.boston.gov/departments/analytics-team/data-boston-police-department), [Cambridge daily log announcement](https://www.cambridgema.gov/departments/opendata/news/2025/05/revampeddailypolicelognowavailableasopendata).

## 6 Market size without a fictional TAM

Boston offers a large set of potential journeys. It does not follow that a new navigation subscription has a large obtainable market.

The November 2026 Open Doors release reports **80,419 international students in Massachusetts in 2025/26**, down 4.4%, and **1,146,163 nationally**, down 2.7%. The national count includes Optional Practical Training participants. These are population stocks covering an academic year, not numbers of new Boston arrivals. New national international enrollment was 228,123, down 17.7%. [Open Doors 2026](https://opendoorsdata.org/wp-content/uploads/2026/11/OD26_Fast-Facts.pdf).

Meet Boston reports **2.2 million international visitors for 2025**. Its current domestic visitor metric is 38.7 million. The Massachusetts tourism office reports **2.1 million international visitors statewide**, down 16.8%, using its own study. The regional number exceeding the state number is a warning against combining series with different definitions, suppliers, or methods. This report uses the Meet Boston figure only inside its own illustrative scenario, and does not reconcile the incompatible totals. [Meet Boston statistics](https://www.meetboston.com/press-room/statistics-and-reports/), [Massachusetts tourism study](https://www.visitma.com/media-industry-portal/2025-massachusetts-tourism-economic-impact-study/).

MassDOT's FY2025 tracker records **264.4 million MBTA unlinked passenger trips**, including 93.3 million heavy rail and 44.5 million light rail trips. A transfer can generate multiple unlinked trips, and one commuter generates many trips. These figures are not unique people, newcomers, or paying customers. [MassDOT tracker](https://www.massdottracker.com/?division_equal=%5B%22MBTA%22%5D).

### Bottom-up scenarios

Every price, adoption rate, and buyer count below is an explicit assumption. These are arithmetic scenarios, not TAM estimates established by this research.

| Scenario | Calculation | What it shows |
| --- | --- | --- |
| Massachusetts student population at assumed $10 per person per year | 80,419 × $10 = **$804,190/year** at hypothetical 100% coverage | A student-only Massachusetts product is small even before realistic penetration. This is not a count of annual arrivals. |
| National international student population at assumed $10 | 1,146,163 × $10 = **$11.46 million/year** at hypothetical 100% coverage | This narrow demographic alone cannot support a huge outcome at a low price without implausibly high penetration or adjacent segments. |
| Boston visitor guide | 2.2 million × assumed 2% conversion × assumed $5 = **$220,000/year** | A useful local product can remain a modest business. This is transaction revenue, not recurring subscription ARR. |
| Early institutional business | Assumed 10 institutions × $10,000/year = **$100,000 ARR** | Achievable scale to investigate, with no verified ten-buyer demand yet. |
| Larger institutional business | Assumed 100 institutions × $15,000/year = **$1.5 million ARR** | Requires repeatable sales, multiple locations, and manageable customization. |
| Venture ambition | Assumed 500 buyers × $20,000/year = **$10 million ARR** | A scale requirement to test, not evidence that these buyers or budgets exist. |

There is no defensible quantified TAM, SAM, or SOM yet. A true serviceable market needs a census of eligible institutions, the relevant budget, supported geographies, procurement constraints, and the portion willing to use this guide. A credible obtainable market needs observed acquisition and renewal rates. No prospect census or paid-conversion dataset was produced by this desk research.

The current demand environment also has headwinds. The latest student count is declining, and the Massachusetts tourism series shows a 2025 international visitor decline. Treating international mobility as an automatic growth story would misread the current data. The 2026 World Cup is already past as of this report's date and is not a future launch catalyst.

## 7 Which version could become a business

These are analytical judgments based on the evidence above, not measured investment scores.

| Direction | Strength | Main obstacle | Recommendation |
| --- | --- | --- | --- |
| Verified station guidance for institutional newcomer cohorts | Specific failure moment, existing data, cheap manual comparison, possible distribution owner. | Powerful direct competitors and unproven institution-level ROI. | Test first. |
| Environmental walking routes, particularly after dark | A recognizable concern and potentially useful local attributes. | Incomplete data, uncertain preferences, bias, liability, and no demonstrated reduction in harm. | Investigate separately after user demand and data quality are established. |
| Scenic runs and rides | Frequent use and a comparatively buildable demonstration. | Many mature and free alternatives, existing activity networks, modest route-only willingness to pay. | Plausible focused product, weak standalone venture case without a distribution advantage. |
| Visual positioning platform for venues | Institution-facing need and possible maintained-data value. | Established platforms, capture permissions, device performance, field operations, and long sales cycles. | Do not build a new platform before comparing suppliers on a paid deployment. |
| Relocation task guidance | Clear administrative friction and employer spending in adjacent services. | Professional expertise, content maintenance, case-specific rules, and strong service providers. | Treat as a separate startup hypothesis with its own buyer research. |

The recommended station direction is not automatically the largest market. It is the cheapest way to test whether the founder can produce a differentiated outcome and secure distribution. If those tests fail, expensive camera work will not repair the business.

## 8 Business models and unit economics

### Institutional distribution is the first model to test

The institution supplies access to an arriving cohort. The product supplies a bounded set of verified journeys, maintenance, and aggregate outcome evidence. This model has precedents in Transit, Waymap, and venue navigation, but the proposed university segment remains unvalidated.

Test a $2,000-$5,000 paid pilot and discuss a $5,000-$15,000 annual contract only as a price experiment. Separate initial verification from recurring maintenance. A bespoke integration for every partner can turn software revenue into a labor-intensive service.

The buyer must value the outcome enough. For example, **1,000 arriving users × assumed 10% needing travel help × 20 minutes × $40/hour = about $1,333 of staff time**. That would not support a $10,000 annual fee on support savings alone. Under a much larger assumed burden, **5,000 users × 20% × 30 minutes × $50/hour = $25,000**. These examples show why actual workflow evidence is essential. They do not establish either institution's costs.

### Maintenance can dominate computing cost

Consider a hypothetical $10,000 annual account. If route verification and maintenance require 60 hours at an assumed fully loaded $60/hour, plus $300 hosting and $500 other direct support, direct cost is $4,400. Contribution is $5,600, or 56%, before sales, administration, insurance, and product development.

If maintenance falls to 20 hours with the same other assumptions, direct cost is $2,000 and contribution is $8,000, or 80%. This is why coverage freshness and operational design matter more to early economics than reducing a model call by a fraction of a cent.

An illustrative acquisition cost of 80 founder sales hours at $80/hour plus $1,000 travel is $7,400. Against $5,600 annual contribution, simple acquisition payback is about **15.9 months**, assuming the customer remains active and pays as expected. Actual acquisition cost, sales cycle, renewal, support burden, and collection timing are unknown. No lifetime value is estimated without retention evidence.

### Consumer subscription is a harder opening

Consumers already have free maps, free transit guidance, and inexpensive route products. Someone visiting once may have no reason to renew. Subscription economics require sustained value beyond a single orientation problem. Paid advertising is especially risky before repeat use is observed.

A one-time visitor guide could be a useful small business or institutional benefit. It should not be described as recurring software revenue unless there is an actual recurring purchase agreement.

### Selling to transport operators is possible but competitive

Operators have a relevant problem and established purchasing patterns, but competitors already have deployments. Transit publishes cooperative purchasing and procurement resources. A first-time founder should expect accessibility, security, reliability, legal, insurance, and procurement questions rather than assume a quick app-store-style sale. The length and cost of this startup's sales cycle remain unknown. [Transit procurement information](https://resources.transitapp.com/article/510-contract-with-transit).

## 9 Defensibility

A chat interface, scenic toggle, adjustable weights, larger destination label, or ordinary public GTFS ingestion is easy to reproduce. A Boston reference corpus also has no automatic exclusivity. An incumbent can use public records and capture overlapping areas.

A more plausible advantage would combine verified decision-point data, maintained recovery instructions, a record of which guidance prevents errors, and an institutional channel that reaches users before travel. These assets become meaningful only if they improve outcomes and are economical to maintain. Exclusive distribution, proprietary training data, and a self-reinforcing network are not established facts.

User route choices can improve preferences, but that is not automatically a network effect. One person's completed journey does not necessarily make another person's product more valuable. Any aggregate learning also needs consent, controls for confounding, and a retention policy. The paper's preference-learning ambition should not become a reason to collect movement histories before their value is shown.

The strongest claim to aim for is operationally specific: fewer mistakes on a defined set of unfamiliar journeys, with a reliable process for detecting and correcting stale instructions. It is more defensible than claiming an unmeasured safer route or generic AI navigation.

## 10 Technical claims that need correction before development

### Route weighting is established technology

GraphHopper already documents per-edge attributes, customizable weights, and request-level routing changes. OpenTripPlanner builds multimodal networks from OSM, GTFS, and live feeds. Reusing an established engine should be evaluated before building a custom multimodal router. This does not prove that every desired objective is supported without extension. [GraphHopper custom models](https://github.com/graphhopper/graphhopper/blob/master/docs/core/custom-models.md), [OpenTripPlanner data sources](https://docs.opentripplanner.org/en/latest/Data-Sources/).

The older repository's description about editing Google's algorithm should be treated as an informal project description. This proposal would control its own routing data and engine or use an allowed customization interface. It does not establish access to Google's internal cost function.

### ALT is not automatically metric-independent

The paper says landmark preprocessing accepts arbitrary changing weights natively without metric dependence. That is incomplete. A landmark heuristic must remain a lower bound for the queried metric. Reusing distances computed for a higher-cost metric after reducing some edge costs can overestimate and invalidate optimality. GraphHopper explicitly restricts compatible request changes under landmark preparation. [Custom-model constraints](https://github.com/graphhopper/graphhopper/blob/master/docs/core/custom-models.md).

Possible approaches include a conservative common lower-bound metric, compatible fixed profiles, appropriately combined lower bounds, or ordinary Dijkstra/A* as a correctness baseline. Each requires a proof for the actual cost definition. No 1-10 millisecond query claim was benchmarked here.

The blanket rejection of contraction hierarchies also overlooks customizable contraction hierarchies. They separate metric-independent ordering from later metric customization. That does not make them the right first implementation, but it means the proposed technical exclusion is overstated. [Dibbelt, Strasser, and Wagner, 2016](https://doi.org/10.1145/2886843). This is foundational work older than 18 months, cited for the algorithmic property rather than current product performance.

### The loop radius and binary search need correction

The paper claims a 10-kilometer loop cannot leave a roughly 1.6-kilometer radius. That is a circular-route approximation, not a valid bound on an arbitrary closed walk. A closed walk of length L can reach a point up to L/2 from its origin in the travel metric. A 10-kilometer out-and-back can reach 5 kilometers away. Excluding all anchors outside 1.6 kilometers can discard valid useful routes.

Moving anchors outward in a street network also does not guarantee a monotonically increasing routed loop length. Bridges, barriers, one-way edges, and changing shortest paths can cause discontinuities. Binary search is justified only with the needed monotonicity. A bounded sampling search is a simpler honest baseline when that property is absent. These are mathematical checks of the paper, not measured failures of its repository.

### Nighttime does not justify making traffic a minor concern

The paper says dominant pedestrian risk shifts from vehicle conflict to isolation after dark and reduces the traffic penalty. This is unsupported as a universal risk model. NHTSA's June 2026 report says 76% of pedestrian traffic fatalities in 2024 occurred in darkness. That is a U.S. aggregate, not a causal estimate for any Boston route, but it is strong reason not to casually reduce traffic protection at night. [NHTSA 2024 pedestrian data](https://crashstats.nhtsa.dot.gov/Api/Public/ViewPublication/813818).

Comfort, perceived personal security, collision exposure, and assault risk are different outcomes. Let users express preferences about lighting or activity. Do not merge these into an asserted universal definition of safety or infer reduced harm from a higher composite score.

Environmental proxies can also correlate with demographics and disadvantage. Familiarity-based personalization does not remove every disparate impact simply because the explanation discusses the user. A route disparity audit is useful but needs an explicit design, thresholds, and substantive review. The paper has not demonstrated that its proposed mitigation eliminates bias.

### Hard constraints require trustworthy inputs and explicit semantics

The paper calls night exclusions independent of data quality. They are only as good as their lighting, opening-hours, access, and sidewalk inputs. An unknown `lit` field must not silently mean either definitely lit or definitely unlit. Inferring the presence of a lighting pole does not establish working lighting at pavement level.

Separate legal closure, prohibited access, and required accessibility constraints from optional comfort preferences. If the graph is disconnected, the software must explain the unsupported journey or ask about relaxing an optional preference. It must not silently reopen a closed park or route through an inaccessible segment to obtain an answer.

“No stairs” also needs a constraint, not merely a larger effort weight. A sufficiently attractive alternative objective can otherwise outweigh the penalty. Wheelchair suitability needs continuous verified paths and facility state, not just a station-level flag. [GTFS definitions](https://gtfs.org/documentation/schedule/reference/), [OpenTripPlanner accessibility limitations](https://docs.opentripplanner.org/en/latest/Accessibility/).

### Transit guidance needs more than a scheduled destination

Trip destinations, platform names, and passage signs can differ. Scheduled trips can also terminate differently during disruption. Use the next physical decision's cue, service date, branch, actual stopping pattern, directed entrance, and relevant alerts. Never derive the right train solely from its last stop or assume every operator supplies complete pathways.

Offline viewing is feasible, but cached data cannot reveal a newly issued service alert or elevator outage. Without a reliable underground position or user confirmation, a stop countdown must not pretend it is tracking live progress. The product needs explicit scheduled, live, cached, and uncertain states. Transit already documents the same broad offline limitation. [Transit offline documentation](https://help.transitapp.com/article/90-does-transit-work-offline), [MBTA real-time changes](https://github.com/mbta/gtfs-documentation/blob/master/reference/gtfs-realtime.md).

### Model and battery budgets are hypotheses

The paper gives highly specific on-device model latency, parsing mix, visual extraction, route, and battery assumptions without target hardware or a reproducible workload. First-token latency is not full validated-intent latency. Lower-resolution visual-inertial tracking is not free energy use, and phone support varies. Measure p50 and p95 task latency, thermal behavior, memory, cold starts, and battery on representative devices before committing to the cascade.

Do not display a speculative routing instruction until its origin, intent, access constraints, and relevant pose are validated. Speculation can hide server work without exposing a guessed route to the traveler.

A proper-name check is useful but insufficient to ensure truthful guidance. An instruction can use valid place names while giving the wrong branch, direction, number of stops, or turn. Deterministic critical instructions are a stronger first boundary.

### A dependency graph with deadlocks is not yet a DAG

The relocation section describes an acyclic task graph while discussing prerequisite deadlocks. Cycles need detection and a curated valid alternative before topological scheduling can succeed. Practical document acceptance, status-specific rules, and appointment availability require expert-maintained content. Calling both problems routing does not reduce that work.

## 11 Data rights, permissions, and privacy

The paper is right to treat imagery licensing as a design constraint. Google's reviewed Maps Platform terms restrict scraping, caching except where permitted, and creating content from Maps content. A publicly viewable Street View image is not an unrestricted training or derived-dataset asset. Review the relevant service-specific terms for a concrete plan rather than assume all uses have the same rule. [Google Maps Platform terms](https://cloud.google.com/maps-platform/terms).

Mapillary's help page describes CC BY-SA imagery and attribution. KartaView's terms describe CC BY-SA 4.0 imagery and spatial data. API access, dataset redistribution, derived material, attribution, and share-alike implications need a dataset-specific review. Neither license label proves that arbitrary bulk ingestion and commercial use is operationally available for the desired corpus. [Mapillary license guidance](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data), [KartaView terms](https://kartaview.org/terms).

MassDOT offers transit data under a developer license. Its grant is limited and revocable, so “open” should not be read as unrestricted ownership. Keep attribution and applicable obligations in the implementation plan. [MassDOT developer agreement](https://www.mass.gov/doc/developers-license-agreement-11132009/download). The agreement's document date is historical even though the file remains available. This research has not obtained an individualized legal interpretation.

Station capture may have material costs. MBTA Realty's public commercial filming page lists a $1,000 administration fee and zone-based location fees, including $10,000 for an eight-hour Zone 1 booking. That is a published commercial filming schedule, **not a quoted cost for smartphone mapping or this project**. Ask which permission and tariff apply before budgeting capture. A lightweight survey or institutional agreement could follow a different process. [MBTA filming and sampling](https://mbtarealty.com/filming-and-sampling/).

The product's data could reveal home, work, habits, and periods of vulnerability. On-device storage and ephemeral requests reduce exposure but do not make descriptors anonymous. Start with explicit station selection and minimal aggregate outcomes if those solve the pilot. Do not collect a familiarity history merely because a later feature might use it.

FTC actions concerning precise location data show that undisclosed collection, consent, and secondary uses are consequential. The 2024 InMarket action is a historical enforcement example, not a complete 2026 privacy-law analysis. A public launch needs review for the actual jurisdictions, users, SDKs, and data flows. [FTC InMarket action](https://www.ftc.gov/news-events/news/press-releases/2024/01/ftc-order-will-ban-inmarket-selling-precise-consumer-location-data).

The relocation product would add nationality, household, employment, and possibly health or immigration-related information. That is another reason to evaluate it separately. A disclaimer or a rule against calculating tax does not by itself settle every professional-advice or privacy obligation.

## 12 Distribution and the first 100 users

For the proposed station experiment, the first 100 users should come through a defined arriving cohort or a relevant community relationship. A university orientation link, accommodation arrival page, or employer onboarding guide is a plausible route. None of these relationships is secured.

Measure actual distribution. Being allowed to place a link in a long orientation email is not the same as reaching a traveler at the moment of need. Track recipients, opens, supported journeys, completed tasks, and returns. Use a plain link or code before requiring another application install.

Interview newcomers who do not use the guide too. They may have an easier route, adequate incumbent assistance, language needs outside the pilot, or concerns about relying on an unfamiliar product. These are product findings, not acquisition failures to conceal.

Avoid broad paid acquisition until the product shows task improvement and repeatable distribution. A map startup can spend heavily to reach users who already have a free default. No defensible paid CAC estimate was established by desk research.

An institution-facing pilot can also fail through seasonal demand. Arrival cohorts create bursts of use and limited opportunities to retest. Validate during a real cohort and account for the calendar before promising a software timeline.

## 13 Build order and realistic effort

The original paper puts route-quality proof before transit guidance. The recommended startup experiment reverses that priority because it tests a narrower customer outcome with much less data and no camera. This is a strategic proposal, not a correction to an implemented system.

Begin with interviews and manually verified guides. Compare against existing applications on actual phones. Test paid distribution. Only then select the smallest implementation that solves a confirmed gap.

A bounded transit guide can initially rely on curated journey material, public feed facts, deterministic instructions, and explicit user confirmation. It does not require a full-city graph, crime model, learned familiarity, visual reconstruction, on-device language model, or simultaneous running and relocation products.

The original phase estimates total 44-60 person-weeks if all phases are sequential, including the relocation track. Phases 0-7 total 36-50 weeks. These sums exclude uncertainty about hiring, permissions, capture, device support, partner procurement, and maintenance. The separate 6-8-week demo claim is plausible only as a highly constrained demonstration hypothesis, not a production or business validation estimate.

The [project brief](../01-project/project-brief.md) leaves software decisions open. The [validation plan](../03-validation/validation-plan.md) proposes a first month of discovery and comparison when access and recruitment are available. No implementation has begun, in accordance with the founder's request.

## 14 Risks ranked by business consequence

| Risk | Current evidence | What would reduce uncertainty |
| --- | --- | --- |
| Existing products already solve the chosen task well enough | Strong feature overlap is documented. Comparative Boston performance is unmeasured. | Counterbalanced field comparison against the strongest incumbent. |
| No buyer has sufficient pain or budget | Adjacent institutional spending exists, but no buyer for this product is validated. | Budget-owner interviews, paid pilots, and renewal evidence. |
| Coverage and maintenance consume margin | Feed gaps, changing service, and capture requirements are documented. Local costs are unknown. | Record verification and refresh hours per supported journey and customer. |
| Navigation errors damage trust or cause harm | The product gives instructions in physical environments. No field reliability measurement exists. | Narrow scope, verified access, conflict handling, incident review, and conservative recovery. |
| Scope expands before validation | The paper combines several product lines and a long technical roadmap. | Keep one customer and one primary outcome until the decision gate is met. |

Privacy, unfair routing outcomes, professional-advice boundaries, data rights, phone support, and procurement remain material within their affected product lines. They should be addressed through the actual chosen scope rather than a generic checklist detached from what is being built.

## 15 What would change the recommendation

I would become more positive about the station startup after observing a repeated costly failure that incumbents do not handle, a meaningful reduction in errors, two independent paid distribution partners, affordable route maintenance, and evidence that a second partner can use the same core product without extensive customization.

I would become more positive about venture scale after a second city demonstrates comparable outcomes and economics, with a repeatable acquisition process and a credible path beyond a small arrival cohort. More features, a larger model, or better demo visuals would not substitute for that evidence.

I would stop pursuing the broad suite if its users cannot name a primary job, if the strongest alternatives already satisfy that job, or if payment depends on features from several unrelated businesses. I would reassess the station direction if field improvement is negligible or ten qualified buyer conversations produce no relevant budget and no paid experiment.

The cheapest next test is one real newcomer journey and one staff conversation about its cost. The practical project to keep in mind is **verified station guidance with measurable newcomer outcomes**, while treating consumer routing, visual positioning, and relocation as separate hypotheses until their own evidence supports them.

## 16 Evidence limits and unresolved questions

This report combines the supplied paper, official product documentation, operator and government sources, current public data, dated financing announcements, and a small set of public discussions. It is extensive desk research with one feed inspection. It is not a customer discovery study, legal opinion, production audit, investment valuation, or field performance evaluation.

The exact current Boston feature coverage of each competitor remains untested. No representative rate of wrong boarding or station confusion was found. No credible institution-specific willingness to pay, conversion, retention, or independent accuracy comparison was established. The founder's Boston access, available time, budget, and partner relationships remain unknown.

Public counts use different periods and definitions. Current web pages can contain old claims, regional prices, or vendor-selected examples. The [source register](sources.md) distinguishes publication dates from retrieval dates and flags historical references. The MBTA audit is reproducible against its identified snapshot, but no count proves physical correctness.

## Appendix Algorithm feasibility and time-space bounds

This is static reasoning about proposed designs. It is not a review or benchmark of the earlier repository. Let V and E be graph vertices and edges, k the landmark count, P the number of candidate loop evaluations, and a the number of route legs evaluated per loop.

### 1 Complexity audit

Reading and indexing an ordinary GTFS table is linear in its records, assuming bounded field sizes. Joining repeated identifiers by dictionary lookup is expected linear across the inputs, with memory proportional to the indexed records. Stop-time data can dominate volume. The feed audit loaded only the tables needed for its descriptive questions.

For a static nonnegative graph, heap-based Dijkstra has a standard O((V + E) log V) bound under the usual decrease-key heap model, with O(V) auxiliary search state in addition to the O(V + E) stored graph. Practical lazy-heap implementations can retain more queue entries and need their own memory accounting. A* shares broad worst-case behavior and needs a valid lower bound. General time-dependent multimodal routing adds service and state dimensions not captured by a single static-edge formula.

### 2 Bottleneck isolation

Landmark preparation performs shortest-path work for selected landmarks and stores O(kV) distances. Changing the cost function is a correctness issue before it is a speed issue. Attribute scoring and feed updates can also dominate query work if recomputed inside each request. Prepare stable inputs outside the request and define freshness before adding a cache.

A loop search performs approximately P × a route queries, plus evaluating and comparing candidate paths. It is misleading to infer subsecond performance from the duration of one shortest-path call. Route reconstruction, repeated-edge checks, alternative overlap, and output size must also be counted. The NP-hard optimization goal requires a bounded heuristic, not a promise of exact global optimality.

### 3 Selected proposal

For the current validation stage, use checked static journeys and a small station graph only if needed to answer the experiment. No production algorithm is selected or implemented. If software is later authorized, establish correctness with a small reference route calculation and test actual scale before adding landmarks or a more elaborate index.

Keep a hard invariant: a displayed step must be supported by the selected journey state and verified access conditions. An optimization that returns an unsupported or inaccessible route is not an acceptable speed improvement.

### 4 Time-space tradeoffs

| Option | Query or evaluation work | Additional storage | Preparation and correctness conditions | Decision now |
| --- | --- | --- | --- | --- |
| Manually checked pilot journeys | O(number of displayed steps) to read a prepared journey | Proportional to supported journeys and their steps | Human verification and a freshness policy | Best first comparison, before software. |
| Static Dijkstra reference | O((V + E) log V) with the stated heap model | O(V) search state plus stored graph | Nonnegative static edge weights | Useful correctness reference if routing is later needed. |
| A* with conservative heuristic | Broad worst-case bound comparable to the reference | Search state and any heuristic data | Prove admissibility for every allowed objective | Evaluate after the actual metric is defined. |
| ALT with k landmarks | Search work plus O(k) heuristic evaluation where used, with no guaranteed small search region | O(kV) stored distances plus query state | O(k) shortest-path preparations, possibly forward and reverse, and valid lower bounds under changes | No need for the first study. |
| Candidate loop search | P × a route-query cost, plus path scoring and overlap checks | Candidate paths and shared graph or index | Bounded work, repetition rules, access constraints, and no assumed monotonicity | Separate product experiment. |

No theoretical comparison in this appendix establishes observed latency, battery life, user preference, or behavior preservation in an application. Infrastructure, database, concurrency, and device runtime behavior remain untested because no product was implemented.

/**
 * Local evidence workbench. Leaflet renders source geometry, while the Python
 * service owns graph/search/evidence semantics. No routing is delegated to tiles.
 * All source strings use textContent. Only fixed developer-authored marker HTML
 * enters Leaflet divIcon. Residential case/profile state stays on this machine.
 */
"use strict";

const $ = (selector) => document.querySelector(selector);
const state = { catalog: null, route: null, selected: null, review: null, request: 0, edgeRequest: 0, layerRequest: 0, layers: new Map(), tileFailed: false };
const map = L.map("map", { zoomControl: false, preferCanvas: true }).setView([42.359, -71.101], 15);
L.control.zoom({ position: "topright" }).addTo(map);
// Local OSM geometry still requires attribution when remote tiles are disabled.
map.attributionControl.addAttribution('Local graph: &copy; <a href="https://www.openstreetmap.org/copyright">OSM contributors</a> · Cambridge GIS · DCR');
const canvas = L.canvas({ padding: 0.3 });
const routeGroup = L.layerGroup().addTo(map);
const selectedGroup = L.layerGroup().addTo(map);
const costLabels = { walking: "Physical walking time", historical: "Reported history context", lighting: "Light inventory support", surface: "OSM surface cues", familiarity: "Unfamiliar segments", total: "Combined preference cost" };

/** Keep the graph usable when the external, attributed basemap is unavailable. */
const tiles = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: 'Tiles: &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' }).addTo(map);
tiles.on("tileerror", () => { state.tileFailed = true; mapNotice("Basemap tiles unavailable. Local source layers and routing still work."); });

/** Read automatic timing or an explicitly chosen deterministic test override. */
function scenario() { return $("input[name=scenario]:checked").value; }

/** Format a browser-local wall time for the native minute-resolution control. */
function localDepartureValue(date) {
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
}

/** Preserve an explicit instant and reject a wall time skipped by local DST. */
function departureInstant() {
  const value = $("#departure-at").value;
  const date = new Date(value);
  if (!value || !Number.isFinite(date.getTime())) throw new Error("Choose a valid departure date and time.");
  if (localDepartureValue(date) !== value.slice(0, 16)) throw new Error("That local time does not exist because the clocks change. Choose another departure.");
  return date.toISOString();
}

/** Manual overrides do not silently use or validate a hidden departure value. */
function updateDepartureControls() {
  const automatic = scenario() === "auto";
  $("#departure-controls").hidden = !automatic;
  $("#departure-at").disabled = !automatic;
}

/** Source-edge inspection uses the displayed route's already resolved factor. */
function edgeQuery(id) {
  return new URLSearchParams({ id, scenario: state.route.scenario, night_factor: state.route.temporal.night_factor, context_token: state.route.context_token });
}

/** Download matching results, exposing stale-source/profile failures in the UI. */
async function downloadRoute(event) {
  event.preventDefault();
  const link = event.currentTarget;
  try {
    const response = await fetch(link.href);
    if (!response.ok) throw new Error((await response.json()).error || "Could not download this journey.");
    const url = URL.createObjectURL(await response.blob());
    const download = document.createElement("a");
    download.href = url;
    download.download = link.id === "csv-export" ? "local-segments.csv" : "local-route.geojson";
    document.body.append(download);
    download.click();
    download.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (error) { status(error.message, true); }
}

/** Create a safe text element, including for raw source attributes and flags. */
function element(tag, text, className = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}

/** Fetch same-origin JSON and promote HTTP/data failures into visible UI errors. */
async function api(path, payload) {
  const response = await fetch(path, payload === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  const body = await response.json();
  if (!response.ok) throw new Error(body.error || `Request failed (${response.status})`);
  return body;
}

/** Announce completion and errors accessibly, without hiding a stale map result. */
function status(text, error = false) {
  $("#status").textContent = text;
  $("#status").classList.toggle("error", error);
}

/** Display source/display limits over the map rather than silently dropping them. */
function mapNotice(text) {
  $("#map-notice").textContent = text;
  $("#map-notice").hidden = !text;
}

/** Ignore older mutation responses that arrive after a newer local state revision. */
function acceptReview(value) {
  if ((value.revision || 0) >= (state.review?.revision || 0)) state.review = value;
}

/** Fit only the current recommendation, with reduced-motion and mobile defaults. */
function fitRoute() {
  if (!state.route) return;
  const bounds = L.latLngBounds(state.route.geometry.map(([lon, lat]) => [lat, lon]));
  map.fitBounds(bounds, { padding: [38, 38], animate: false, maxZoom: 17 });
}

/** Remove remote tiles before moving to a private view unless explicitly enabled. */
function applyBasemapPolicy() {
  const privateCase = state.catalog.cases.find((item) => item.id === $("#case-select").value)?.private;
  $("#private-tile-control").hidden = !privateCase;
  if (privateCase && !$("#private-tiles").checked) {
    map.removeLayer(tiles);
    $('#layer-inputs input[value="graph"]').checked = true;
  } else if (!map.hasLayer(tiles)) tiles.addTo(map);
}

/** Export the exact viewport subset with IDs/directions and visible truncation metadata. */
function updateLayerExport() {
  const bounds = map.getBounds();
  const bbox = [bounds.getWest(), bounds.getSouth(), bounds.getEast(), bounds.getNorth()].join(",");
  $("#layer-export").href = `/api/export/layer.geojson?${new URLSearchParams({ layer: $("#export-layer").value, bbox })}`;
}

/** Retrieve and draw one route. Tokens prevent a slower old response replacing a new one. */
async function calculate(fit = true) {
  applyBasemapPolicy();
  const token = ++state.request;
  $("#route-button").disabled = true;
  status("Calculating against the frozen source snapshot…");
  routeGroup.clearLayers();
  closeInspector();
  state.route = null;
  $("#route-summary").hidden = true;
  try {
    const payload = { case_id: $("#case-select").value, scenario: scenario() };
    if (payload.scenario === "auto") payload.departure_at = departureInstant();
    const result = await api("/api/route", payload);
    if (token !== state.request) return;
    state.route = result;
    drawRoute(result);
    showSummary(result);
    status(`One route · ${result.segments.length} sampled segments · A* ${Math.round(result.search_ms)} ms`);
    if (fit) fitRoute();
  } catch (error) {
    if (token === state.request) status(error.message, true);
  } finally {
    if (token === state.request) $("#route-button").disabled = false;
  }
}

/** Draw the physical source path. Endpoint approach gaps are shown as dotted lines. */
function drawRoute(route) {
  const points = route.geometry.map(([lon, lat]) => [lat, lon]);
  L.polyline(points, { color: "#fffef7", weight: 9, opacity: 0.95, interactive: false }).addTo(routeGroup);
  L.polyline(points, { color: "#14796f", weight: 5, opacity: 1, interactive: false }).addTo(routeGroup);
  // Invisible wider hit segments make the exact ordered edge IDs inspectable.
  route.segments.forEach((part, index) => {
    L.polyline([points[index], points[index + 1]], { color: "#14796f", weight: 16, opacity: 0, renderer: canvas }).on("click", () => inspectEdge(part.base_id)).addTo(routeGroup);
  });
  const selectedCase = state.catalog.cases.find((item) => item.id === route.case_id);
  [selectedCase.origin, selectedCase.destination].forEach((endpoint, index) => {
    const point = [endpoint.point[1], endpoint.point[0]];
    const snap = route.snaps[index].point;
    L.polyline([point, [snap[1], snap[0]]], { color: "#667c72", weight: 2, dashArray: "3 4", interactive: false }).addTo(routeGroup);
    const icon = L.divIcon({ html: index ? '<div class="map-pin destination">B</div>' : '<div class="map-pin">A</div>', className: "", iconSize: [23, 23], iconAnchor: [11, 11] });
    const label = element("span", endpoint.name);
    L.marker(point, { icon, title: endpoint.name }).bindTooltip(label).addTo(routeGroup);
  });
}

/** Populate costs, coverage and export links, keeping physical time separate. */
function showSummary(route) {
  const selectedCase = state.catalog.cases.find((item) => item.id === route.case_id);
  $("#origin-name").textContent = selectedCase.origin.name;
  $("#destination-name").textContent = selectedCase.destination.name;
  $("#route-minutes").textContent = `${(route.seconds / 60).toFixed(1)} min`;
  $("#route-distance").textContent = route.distance_m >= 1000 ? `${(route.distance_m / 1000).toFixed(2)} km` : `${Math.round(route.distance_m)} m`;
  $("#snap-note").textContent = `Unmodeled approach distances: ${route.snaps.map((snap) => `${snap.distance_m.toFixed(1)} m`).join(" / ")}. Verify entrances and crossings in person.`;
  const timing = route.temporal;
  const historyMultiplier = 1 + (route.model.night_crime_multiplier - 1) * timing.night_factor;
  let timingText = `Manual ${timing.phase} test override. `;
  if (timing.mode === "automatic") {
    const format = new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric", year: "numeric", hour: "numeric", minute: "2-digit", timeZoneName: "shortOffset" });
    timingText = `Depart ${format.format(new Date(timing.departure_utc))}. Arrive ${format.format(new Date(timing.arrival_utc))}. `;
  }
  if (timing.phase === "day") timingText += "Daylight throughout. ";
  timingText += `Night influence: ${(timing.night_factor * 100).toFixed(1)}% across the whole route. Historical preference ${historyMultiplier.toFixed(2)}× daytime weight.`;
  if (timing.conservative_full_night_fallback) timingText += " The changed walk reaches stronger darkness, so full night weighting is used conservatively.";
  $("#temporal-note").textContent = timingText;
  const costs = $("#cost-breakdown");
  costs.replaceChildren();
  Object.entries(costLabels).forEach(([key, title]) => {
    const row = element("div", "", key === "total" ? "total" : "");
    row.append(element("dt", title), element("dd", `${route.totals[key].toFixed(1)} s`));
    costs.append(row);
  });
  $("#profile-state").textContent = route.familiarity_active ? `Local familiarity active: ${route.known_edge_count} directed edge IDs. Physical evidence is unchanged.` : "Familiarity inactive. Mark a known segment explicitly. Time living in the city is not treated as street knowledge.";
  const coverage = $("#coverage-details");
  coverage.replaceChildren();
  const percent = (key) => `${(100 * (route.coverage[key] || 0) / route.distance_m).toFixed(1)}%`;
  [
    `Cambridge historical area coverage: ${percent("crime_area_m")}. Outside it, history is unknown and uses a visible 0.5 prior.`,
    `Light inventory point within 40 m of sampled midpoint: ${percent("light_within_40m_m")}. Operation and illuminance are unknown.`,
    `OSM surface tag present: ${percent("surface_tag_m")}. Current sidewalk condition is unverified throughout.`,
    `Explicit pedestrian-way representation: ${percent("explicit_pedestrian_m")}. Other segments use a shared road representation, requiring field review.`,
    "Historical category density is not a per-person risk estimate. Sampling spacing is at most 20 m, while crime resolution remains the reporting area.",
    selectedCase.private ? "Pub selected by minimum walking distance among three verified candidates. The candidate list is not exhaustive. Private exports contain this local journey." : "Destination selected by distance among represented Esplanade boundary entries. Day and evening routing enabled for inspection. Current park access is unverified.",
  ].forEach((text) => coverage.append(element("p", text)));
  const query = new URLSearchParams({ case_id: route.case_id, scenario: route.requested_scenario, context_token: route.context_token });
  if (timing.mode === "automatic") query.set("departure_at", timing.departure_utc);
  $("#geojson-export").href = `/api/export/route.geojson?${query}`;
  $("#csv-export").href = `/api/export/segments.csv?${query}`;
  const list = $("#segment-list");
  list.replaceChildren();
  route.segments.forEach((part, index) => {
    const button = element("button", `${index + 1}. ${part.name} · ${part.length_m.toFixed(1)} m`);
    button.type = "button";
    button.addEventListener("click", () => inspectEdge(part.base_id));
    list.append(button);
  });
  $("#route-summary").hidden = false;
}

/** Show a labeled evidence block with plain text instead of unsafe source HTML. */
function evidenceBlock(title, texts) {
  const block = element("section", "", "evidence-block");
  block.append(element("h3", title));
  texts.forEach((text) => block.append(element("p", text)));
  return block;
}

/** Fetch the exact source edge and expose raw tags, source records and assumptions. */
async function inspectEdge(id) {
  if (!state.route) { status("Calculate a journey before inspecting its route context."); return; }
  const token = ++state.edgeRequest;
  try {
    const query = edgeQuery(id);
    const result = await api(`/api/edge?${query}`);
    if (token !== state.edgeRequest) return;
    state.selected = result;
    const { edge, evidence } = result;
    const usedParts = state.route ? state.route.segments.filter((part) => part.base_id === id) : [];
    let costs = result.costs;
    if (usedParts.length) {
      costs = Object.fromEntries(Object.keys(costLabels).map((key) => [key, usedParts.reduce((sum, part) => sum + part.costs[key], 0)]));
      result.route_usage = { length_m: usedParts.reduce((sum, part) => sum + part.length_m, 0), costs };
    }
    $("#edge-name").textContent = edge.tags.name || `Unnamed ${edge.tags.highway}`;
    $("#edge-id").textContent = edge.id;
    const content = $("#edge-content");
    content.replaceChildren();
    content.append(element("p", usedParts.length ? `Route uses ${result.route_usage.length_m.toFixed(1)} m of this ${edge.length_m.toFixed(1)} m source segment. Contributions below use only the route portion.` : "This segment is outside the current recommendation. Contributions below use the complete sampled edge.", "caption"));
    const history = evidence.historical;
    content.append(evidenceBlock("Reported history", [history.status, history.area ? `Reporting area ${history.area}: ${history.selected_reports} selected reports in the fixed two-year window. Area density ${history.density} weighted reports/km².` : "No Cambridge area coverage. Unknown prior = 0.5.", `Contribution: ${costs.historical.toFixed(2)} seconds-equivalent. This does not locate an incident on this street.`]));
    const light = evidence.lighting;
    content.append(evidenceBlock("Lighting inventory", [light.nearest_m === null ? "No inventory point within 200 m of midpoint." : `Nearest fixture record: ${light.nearest_m} m from midpoint.`, light.asset ? `${light.asset.source_id}: ${light.asset.source_age}.` : "Inventory coverage remains uncertain.", `Operating status: unknown. Illumination: unmeasured. Contribution: ${costs.lighting.toFixed(2)} seconds-equivalent.`]));
    content.append(evidenceBlock("Surface & condition", [`OSM surface: ${evidence.surface.osm_surface}. Current condition: unknown.`, evidence.surface.sidewalk_match ? "Midpoint lies in a city sidewalk polygon. Raw GRADE is not interpreted as condition." : "No containing city sidewalk polygon. This does not establish sidewalk absence.", `${evidence.topology.kind}. Physical segment: ${edge.length_m.toFixed(1)} m / ${edge.seconds.toFixed(1)} s.`]));
    content.append(evidenceBlock("Personal preference", [`Familiarity contribution: ${costs.familiarity.toFixed(2)} seconds-equivalent.`, "Knowing a street changes only the preference term. It does not erase physical evidence."]));
    const source = element("a", `Inspect OSM way ${edge.way_id}`, "source-link");
    source.href = `https://www.openstreetmap.org/way/${encodeURIComponent(edge.way_id)}`;
    source.target = "_blank";
    source.rel = "noopener noreferrer";
    content.append(source);
    const raw = element("details", "");
    raw.append(element("summary", "Raw evidence, IDs & component costs"), element("pre", JSON.stringify(result, null, 2)));
    content.append(raw);
    $("#edge-export").href = `/api/export/edge.geojson?${query}`;
    $("#flag-note").value = "";
    $("#flag-status").textContent = "Flags are local observations. They do not silently edit routing data.";
    updateFamiliarButton();
    $("#inspector").hidden = false;
    selectedGroup.clearLayers();
    L.polyline(result.geometry.map(([lon, lat]) => [lat, lon]), { color: "#e89334", weight: 8, interactive: false }).addTo(selectedGroup);
    map.panInside([result.geometry[0][1], result.geometry[0][0]], { animate: false, paddingTopLeft: [20, 20], paddingBottomRight: [340, 80] });
    if (matchMedia("(max-width: 760px)").matches) $("#inspector").scrollIntoView({ block: "center", behavior: "instant" });
  } catch (error) { if (token === state.edgeRequest) status(error.message, true); }
}

/** Close the evidence panel and remove its visual selection together. */
function closeInspector() { ++state.edgeRequest; $("#inspector").hidden = true; selectedGroup.clearLayers(); state.selected = null; }

/** Reflect saved profile state in the selected physical segment's action. */
function updateFamiliarButton() {
  if (!state.selected) return;
  const known = state.review.known_edges.includes(state.selected.edge.id);
  $("#mark-familiar").textContent = known ? "Remove this segment from familiarity" : "Mark this segment familiar";
}

/** Toggle both directions of a physical segment and recalculate the recommendation. */
async function toggleFamiliar() {
  if (!state.selected) return;
  const edge = state.selected.edge;
  const keys = new Set(state.review.known_edges);
  const reverse = `${edge.way_id}:${edge.v}>${edge.u}`;
  if (keys.has(edge.id)) { keys.delete(edge.id); keys.delete(reverse); }
  else keys.add(edge.id);
  try {
    acceptReview(await api("/api/familiarity", { known_edges: [...keys] }));
    await calculate(false);
  } catch (error) { status(error.message, true); }
}

/** Style source layers by their actual type. Crime color represents aggregate context. */
function layerStyle(name, feature) {
  if (name === "crime") return { color: "#9c6c48", weight: 1, fillColor: "#ae7546", fillOpacity: 0.03 + 0.25 * feature.properties.value };
  if (name === "sidewalks") return { color: "#86978b", weight: 0.7, fillOpacity: 0.2 };
  if (name === "park") return { color: "#588c62", weight: 1.5, dashArray: "5 4", fillOpacity: 0.08 };
  if (name === "centerlines") return { color: "#9a8098", weight: 1.5, opacity: 0.7 };
  return { color: "#6e8f99", weight: 1.2, opacity: 0.65 };
}

/** Render one returned subset and attach safe evidence popups or exact-edge actions. */
function renderLayer(name, data) {
  if (state.layers.has(name)) map.removeLayer(state.layers.get(name));
  const layer = L.geoJSON(data, {
    renderer: canvas,
    style: (feature) => layerStyle(name, feature),
    pointToLayer: (feature, latlng) => L.circleMarker(latlng, { renderer: canvas, radius: name === "nodes" ? 2 : 3, color: name === "nodes" ? "#557b8a" : "#fffdf6", weight: 0.8, fillColor: name === "nodes" ? "#557b8a" : "#c58b35", fillOpacity: 0.85 }),
    onEachFeature: (feature, path) => {
      if (name === "graph") path.on("click", () => inspectEdge(feature.properties.id));
      else {
        const block = element("div", "");
        block.append(element("strong", name === "lights" ? "Fixture inventory. Operation unknown." : name === "crime" ? "Historical reporting area. Not incident pins." : name), element("pre", JSON.stringify(feature.properties, null, 2)));
        path.bindPopup(block, { maxWidth: 300, maxHeight: 300 });
      }
    },
  }).addTo(map);
  state.layers.set(name, layer);
  // Keep the recommendation above data layers without losing its hit targets.
  routeGroup.eachLayer((item) => { if (item.bringToFront) item.bringToFront(); });
  selectedGroup.eachLayer((item) => { if (item.bringToFront) item.bringToFront(); });
}

/** Fetch checked layers for the current viewport. Outdated results are discarded. */
async function loadLayers() {
  if (!state.catalog) return;
  const token = ++state.layerRequest;
  const bounds = map.getBounds();
  const bbox = [bounds.getWest(), bounds.getSouth(), bounds.getEast(), bounds.getNorth()].join(",");
  const checked = [...document.querySelectorAll("#layer-inputs input:checked")].map((input) => input.value);
  for (const [name, layer] of state.layers) if (!checked.includes(name)) { map.removeLayer(layer); state.layers.delete(name); }
  const results = await Promise.allSettled(checked.map(async (name) => ({ name, data: await api(`/api/layers/${name}?${new URLSearchParams({ bbox })}`) })));
  if (token !== state.layerRequest) return;
  const notices = [];
  for (const result of results) {
    if (result.status === "rejected") notices.push(result.reason.message);
    else {
      renderLayer(result.value.name, result.value.data);
      if (result.value.data.meta.truncated) notices.push(`${result.value.name}: display limited to 12,000 features. Zoom in for the rest.`);
    }
  }
  if (state.tileFailed) notices.push("Basemap unavailable. Local layers remain usable.");
  if (state.catalog.cases.find((item) => item.id === $("#case-select").value)?.private && !$("#private-tiles").checked) notices.push("Private view: external basemap off. Local graph and source layers only.");
  mapNotice(notices.join(" "));
}

/** List real source URLs/hashes, documented model choices and non-equivalent unknowns. */
function showSources() {
  if (!state.catalog) return;
  const manifest = state.catalog.manifest;
  const method = $("#method-summary");
  method.replaceChildren();
  const note = element("div", "", "method-note");
  [
    `OSM snapshot: ${manifest.osm_source_timestamp}. ${manifest.graph_audit.nodes.toLocaleString()} graph nodes, including ${manifest.graph_audit.derived_sampling_nodes.toLocaleString()} derived sampling points. ${manifest.graph_audit.directed_edges.toLocaleString()} directed edges.`,
    "A* minimizes physical seconds multiplied by (1 + 0.40 × history × (1 + N) + 0.15 × lighting × N + 0.25 × surface + 0.20 × unfamiliarity). N is the whole-route night factor. Daylight lighting contribution is exactly zero.",
    "Automatic timing uses actual route coordinates, departure date and physical walking time. The strongest predicted twilight influence applies to every segment, including a daylight start. Solar elevation ramps from apparent sunset to civil dusk. A changed walk reaching stronger darkness receives conservative full-night weighting.",
    "Full-night historical preference is twice the daytime contribution. This is an assistant-selected prototype preference, not evidence that crime doubles at night. Report timestamps do not establish occurrence-time patterns.",
    "The assistant selected these prototype coefficients before evaluating the cases. The founder required a combined route, real data, familiarity and unbiased inspection. This is not a calibrated safety model.",
    "History uses selected report categories in a two-year window, 180-day recency half-life and area density divided by 200, capped at 1. Unknown historical coverage uses 0.5. These choices need validation.",
    "Lighting support uses nearest inventory distance, with a conservative unknown floor. It cannot identify a dark or failed lamp. Current street condition remains unknown. Familiarity is inactive until a segment is explicitly marked.",
    "Esplanade hours: dawn to dusk, with walk-through/event exceptions. Evening routing is enabled for inspection at the founder's request. Current park access is unverified. Conditional way access is conservatively excluded where unsupported.",
    `Crime snapshot latest report: ${manifest.evidence_audit.crime_latest_report}. ${manifest.evidence_audit.selected_reports} selected reports. Crime map geometry is reporting areas, never incident pins.`,
    "The graph follows supported OSM pedestrian ways and shared road representations. It does not invent a free-space triangulated mesh, barrier crossings or connections where geometries merely overlap.",
  ].forEach((text) => note.append(element("p", text)));
  method.append(note);
  const list = $("#source-list");
  list.replaceChildren();
  manifest.sources.forEach((source) => {
    const card = element("article", "", "source-card");
    const link = element("a", source.id);
    link.href = source.url; link.target = "_blank"; link.rel = "noopener noreferrer";
    const title = element("h3", ""); title.append(link);
    card.append(title, element("p", `${source.feature_count ? `${source.feature_count.toLocaleString()} features · ` : ""}${source.license} · retrieved ${source.retrieved_utc || "unknown for legacy cache"} · validated ${source.accepted_utc || "see receipt"}`), element("p", source.limitations), element("code", `SHA-256 ${source.sha256}`));
    list.append(card);
  });
  const review = element("article", "", "source-card");
  review.append(element("h3", "Local review observations"));
  const snapshots = [{ snapshot: state.review.snapshot, flags: state.review.flags }, ...(state.catalog.previous_snapshots || [])];
  for (const snapshot of snapshots) {
    review.append(element("p", `${snapshot.snapshot === state.review.snapshot ? "Current snapshot" : "Prior snapshot, read-only"}: ${snapshot.snapshot}`, "mono"));
    if (!snapshot.flags.length) review.append(element("p", "No saved observations."));
    for (const flag of snapshot.flags) review.append(element("p", `${flag.created_utc} · ${flag.status} · ${flag.edge_id}: ${flag.note}`));
  }
  list.append(review);
  $("#sources-dialog").showModal();
}

/** Start the public case with an explicit local departure and automatic timing. */
async function initialize() {
  $("#departure-at").value = localDepartureValue(new Date());
  $("#departure-zone").textContent = `Your browser timezone: ${Intl.DateTimeFormat().resolvedOptions().timeZone}. The result shows the selected UTC offset, including daylight saving.`;
  updateDepartureControls();
  $("#route-form").addEventListener("submit", (event) => { event.preventDefault(); calculate(); });
  $("#case-select").addEventListener("change", () => { $("#private-tiles").checked = false; calculate(); });
  document.querySelectorAll("input[name=scenario]").forEach((input) => input.addEventListener("change", () => { updateDepartureControls(); calculate(false); }));
  $("#departure-at").addEventListener("change", () => calculate(false));
  $("#geojson-export").addEventListener("click", downloadRoute);
  $("#csv-export").addEventListener("click", downloadRoute);
  $("#fit-route").addEventListener("click", fitRoute);
  $("#close-inspector").addEventListener("click", closeInspector);
  $("#mark-familiar").addEventListener("click", toggleFamiliar);
  $("#sources-button").addEventListener("click", showSources);
  $("#close-sources").addEventListener("click", () => $("#sources-dialog").close());
  $("#layer-inputs").addEventListener("change", loadLayers);
  $("#export-layer").addEventListener("change", updateLayerExport);
  $("#private-tiles").addEventListener("change", () => { applyBasemapPolicy(); loadLayers(); });
  $("#clear-familiarity").addEventListener("click", async () => {
    try { acceptReview(await api("/api/familiarity", { known_edges: [] })); await calculate(false); }
    catch (error) { status(error.message, true); }
  });
  $("#flag-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!state.selected) return;
    const edgeId = state.selected.edge.id;
    const token = state.edgeRequest;
    try {
      acceptReview(await api("/api/flags", { edge_id: edgeId, note: $("#flag-note").value }));
      if (token === state.edgeRequest && state.selected?.edge.id === edgeId) $("#flag-status").textContent = `Saved locally for ${edgeId}. ${state.review.flags.length} review flag(s). Source evidence and routing were not changed.`;
      else status(`Saved a local observation for segment ${edgeId}.`);
    } catch (error) { if (token === state.edgeRequest) $("#flag-status").textContent = error.message; else status(error.message, true); }
  });
  let debounce;
  map.on("moveend", () => { updateLayerExport(); clearTimeout(debounce); debounce = setTimeout(loadLayers, 180); });
  try {
    state.catalog = await api("/api/status");
    state.review = state.catalog.state;
    const select = $("#case-select");
    select.replaceChildren();
    state.catalog.cases.forEach((item) => { const option = element("option", `${item.private ? "Local · " : ""}${item.name}`); option.value = item.id; select.append(option); });
    select.disabled = false;
    $("#route-button").disabled = false;
    await calculate();
    updateLayerExport();
    await loadLayers();
  } catch (error) { status(`Could not load the real snapshot: ${error.message}`, true); }
}

initialize();

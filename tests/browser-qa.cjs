/**
 * Real Chromium/Edge smoke test against the actual locally built snapshot.
 * Run with Node and Playwright available. NAV_INSPECTOR_NODE_MODULES may point
 * to bundled modules. NAV_INSPECTOR_PYTHON selects the interpreter. Screenshots
 * and logs stay in an ignored/local output directory and may show private data.
 * A separate loopback service/state file prevents QA edits affecting real flags.
 */
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const path = require("node:path");
const { spawn } = require("node:child_process");
let playwright;
try { playwright = require("playwright"); }
catch { playwright = require(path.join(process.env.NAV_INSPECTOR_NODE_MODULES || "", "playwright")); }

const root = path.resolve(__dirname, "..");
const output = path.resolve(process.env.NAV_INSPECTOR_QA_DIR || path.join(root, ".local", "qa"));
const stateFile = path.join(root, ".local", `qa-review-${process.pid}.json`);
const port = Number(process.env.NAV_INSPECTOR_QA_PORT || 8766);
const base = `http://127.0.0.1:${port}`;
const report = { started_utc: new Date().toISOString(), checks: [], console_errors: [], failed_requests: [], screenshots: [] };
const expectedHttpFailures = new Set();
report.expected_http_rejections = [];
report.expected_validation_console = [];
report.cancelled_tile_requests = [];

/** Assert and retain a named observation in the replayable QA report. */
function check(name, value) { assert.ok(value, name); report.checks.push(name); }

/** A real test service reads the same prepared snapshots but uses isolated state. */
function startServer() {
  const child = spawn(process.env.NAV_INSPECTOR_PYTHON || "python", ["-m", "inspector.server", "--port", String(port), "--state-file", stateFile], { cwd: root, windowsHide: true, stdio: ["ignore", "pipe", "pipe"] });
  const ready = new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error("QA server did not become ready")), 25000);
    let log = "";
    child.stdout.on("data", (data) => { log += data; if (log.includes("Inspector ready:")) { clearTimeout(timer); resolve(); } });
    child.stderr.on("data", (data) => { log += data; });
    child.once("error", (error) => { clearTimeout(timer); reject(error); });
    child.once("exit", (code) => { clearTimeout(timer); if (code) reject(new Error(`QA server exited ${code}: ${log}`)); });
  });
  return { child, ready };
}

/** Record browser errors and failed responses for every permitted scenario. */
function observe(page) {
  page.on("pageerror", (error) => report.console_errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") {
      if (expectedHttpFailures.has(message.location().url)) report.expected_validation_console.push(message.text());
      else report.console_errors.push(message.text());
    }
  });
  page.on("requestfailed", (request) => {
    const entry = { url: request.url(), failure: request.failure() };
    // Leaflet cancels obsolete image loads when zooming/removing private tiles.
    // Keep those cancellations visible, while API failures and HTTP errors fail.
    if (entry.url.startsWith("https://tile.openstreetmap.org/") && entry.failure?.errorText === "net::ERR_ABORTED") report.cancelled_tile_requests.push(entry);
    else report.failed_requests.push(entry);
  });
  page.on("response", (response) => {
    if (response.status() === 409 && expectedHttpFailures.has(response.url())) report.expected_http_rejections.push({ url: response.url(), status: 409 });
    else if (response.status() >= 400) report.failed_requests.push({ url: response.url(), status: response.status() });
  });
}

/** Save screenshots with explicit names for later human visual inspection. */
async function screenshot(page, name) {
  const file = path.join(output, name);
  await page.screenshot({ path: file, fullPage: true });
  report.screenshots.push(file);
}

/** Wait for the route result rather than using networkidle on a tiled map. */
async function routeReady(page) { await page.waitForSelector("#route-summary:not([hidden])", { timeout: 15000 }); }

/** Run both real journeys, evidence interactions, exports, evening routing and mobile. */
async function main() {
  await fs.mkdir(output, { recursive: true });
  const server = startServer();
  let browser;
  try {
    await server.ready;
    browser = await playwright.chromium.launch({ headless: true, ...(process.env.NAV_INSPECTOR_BROWSER_CHANNEL ? { channel: process.env.NAV_INSPECTOR_BROWSER_CHANNEL } : {}) });
    const desktop = await browser.newContext({ viewport: { width: 1280, height: 900 }, acceptDownloads: true, timezoneId: "America/New_York" });
    const page = await desktop.newPage();
    const tileRequests = [];
    page.on("request", (request) => { if (request.url().startsWith("https://tile.openstreetmap.org/")) tileRequests.push(request.url()); });
    observe(page);
    const started = Date.now();
    const response = await page.goto(base, { waitUntil: "domcontentloaded" });
    await routeReady(page);
    report.initial_route_ready_ms = Date.now() - started;
    check("Desktop page returns HTTP 200", response.status() === 200);
    check("Default case is the public Central journey", await page.locator("#case-select").inputValue() === "central-esplanade");
    check("Default scenario uses actual solar timing", await page.locator('input[value="auto"]').isChecked());
    check("Departure control identifies the local timezone", await page.locator("#departure-zone").textContent().then(text => text.includes("America/New_York")));
    // Existing deterministic workflow checks keep the explicit day override.
    await page.locator('input[value="day"]').check();
    await routeReady(page);
    check("Desktop has no horizontal overflow", await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await screenshot(page, "desktop-public.png");

    // Source catalog and all layer endpoints must provide actual features.
    await page.locator("#sources-button").click();
    check("Source catalog opens with hashes", await page.locator("#source-list").innerText().then((text) => text.includes("SHA-256")));
    await page.locator("#close-sources").click();
    for (const name of ["graph", "nodes", "crime", "lights", "sidewalks", "centerlines", "park"]) {
      const response = await page.request.get(`${base}/api/layers/${name}?bbox=-71.115,42.35,-71.085,42.37`);
      const body = await response.json();
      check(`${name} layer contains real features`, response.ok() && body.features.length > 0 && body.meta.returned === body.features.length);
    }
    const crimeLoaded = page.waitForResponse((response) => response.url().includes("/api/layers/crime") && response.ok());
    await page.locator('#layer-inputs input[value="crime"]').check();
    await crimeLoaded;
    await page.locator('#layer-inputs input[value="crime"]').uncheck();
    await page.locator('#segment-details summary').click();
    await page.locator("#segment-list button").first().click();
    await page.waitForSelector("#inspector:not([hidden])");
    check("Exact-edge inspector exposes unknown conditions", await page.locator("#edge-content").innerText().then((text) => text.includes("Current condition: unknown")));
    check("Partial endpoint costs explain the route portion", await page.locator("#edge-content").innerText().then((text) => text.includes("Contributions below use only the route portion")));
    await screenshot(page, "desktop-edge-inspection.png");
    for (const selector of ["#edge-export", "#layer-export"]) {
      const downloadPromise = page.waitForEvent("download");
      await page.locator(selector).click();
      check(`${selector} evidence download succeeds`, !(await (await downloadPromise).failure()));
    }

    // Reproduce selection and close races with deliberately reordered responses.
    const routeData = await page.request.post(`${base}/api/route`, { data: { case_id: "central-esplanade", scenario: "day" } }).then((response) => response.json());
    const [firstId, secondId] = routeData.base_edge_ids;
    let releaseEdge;
    const edgeGate = new Promise((resolve) => { releaseEdge = resolve; });
    await page.route("**/api/edge?**", async (request) => { if (new URL(request.request().url()).searchParams.get("id") === firstId) await edgeGate; await request.continue(); });
    const oldRequested = page.waitForRequest((request) => request.url().includes("/api/edge?") && new URL(request.url()).searchParams.get("id") === firstId);
    await page.locator("#segment-list button").nth(0).click();
    await oldRequested;
    await page.locator("#segment-list button").nth(1).click();
    await page.waitForFunction((id) => document.querySelector("#edge-id").textContent === id, secondId);
    const oldReturned = page.waitForResponse((response) => response.url().includes("/api/edge?") && new URL(response.url()).searchParams.get("id") === firstId);
    releaseEdge();
    await oldReturned;
    await page.evaluate(() => new Promise(requestAnimationFrame));
    check("Delayed edge cannot replace a newer selection", await page.locator("#edge-id").textContent() === secondId);
    await page.unroute("**/api/edge?**");

    let releaseClosed;
    const closeGate = new Promise((resolve) => { releaseClosed = resolve; });
    await page.route("**/api/edge?**", async (request) => { await closeGate; await request.continue(); });
    const closingRequest = page.waitForRequest((request) => request.url().includes("/api/edge?"));
    await page.locator("#segment-list button").nth(0).click();
    await closingRequest;
    await page.locator("#close-inspector").click();
    const closedReturned = page.waitForResponse((response) => response.url().includes("/api/edge?"));
    releaseClosed();
    await closedReturned;
    await page.evaluate(() => new Promise(requestAnimationFrame));
    check("Closing a panel invalidates pending edge requests", await page.locator("#inspector").isHidden());
    await page.unroute("**/api/edge?**");
    await page.locator("#segment-list button").first().click();
    await page.waitForSelector("#inspector:not([hidden])");
    await page.locator("#mark-familiar").click();
    await page.waitForFunction(() => document.querySelector("#profile-state").textContent.includes("familiarity active"));
    check("Familiarity recalculates one recommendation", await page.locator("#route-minutes").isVisible());
    await page.locator("#clear-familiarity").click();
    await page.waitForFunction(() => document.querySelector("#profile-state").textContent.includes("Familiarity inactive"));

    // A real winter departure starts before sunset and enters twilight en route.
    await page.locator('input[value="auto"]').check();
    await routeReady(page);
    const twilightResponse = page.waitForResponse(response => response.url().endsWith("/api/route") && response.request().postDataJSON()?.departure_at === "2026-12-21T21:05:00.000Z");
    await page.locator("#departure-at").fill("2026-12-21T16:05");
    await page.locator("#departure-at").dispatchEvent("change");
    const twilight = await (await twilightResponse).json();
    await routeReady(page);
    check("Daylight departure anticipates later twilight", twilight.temporal.night_factor > 0 && twilight.temporal.night_factor < 1);
    check("Twilight affects the initial daylight segment", twilight.segments[0].costs.lighting > 0 && twilight.segments.every(part => part.costs.factors.night_factor === twilight.temporal.night_factor));
    check("Automatic route export pins the departure", await page.locator("#geojson-export").getAttribute("href").then(href => href.includes("scenario=auto") && href.includes("departure_at=")));
    await page.locator("#segment-list button").first().click();
    await page.waitForSelector("#inspector:not([hidden])");
    check("Edge export pins the route twilight factor", await page.locator("#edge-export").getAttribute("href").then(href => Number(new URL(href, base).searchParams.get("night_factor")) === twilight.temporal.night_factor));
    await page.locator("#close-inspector").click();
    await page.locator(".sidebar").evaluate(node => { node.scrollTop = 0; });
    await page.locator("#fit-route").click();
    await screenshot(page, "desktop-public-twilight.png");

    const noonResponse = page.waitForResponse(response => response.url().endsWith("/api/route") && response.request().postDataJSON()?.departure_at === "2026-12-21T17:00:00.000Z");
    await page.locator("#departure-at").fill("2026-12-21T12:00");
    await page.locator("#departure-at").dispatchEvent("change");
    const noon = await (await noonResponse).json();
    await routeReady(page);
    check("Automatic full-day walk has exactly zero lighting cost", noon.temporal.night_factor === 0 && noon.totals.lighting === 0);
    check("Daylight summary does not call zero night influence zero daylight", await page.locator("#temporal-note").textContent().then(text => text.includes("Daylight throughout") && !text.includes("Daylight: 0")));
    // Simulate another tab changing familiarity after this route was displayed.
    await page.request.post(`${base}/api/familiarity`, { data: { known_edges: [noon.segments[0].base_id] } });
    for (const selector of ["#geojson-export", "#csv-export"]) {
      expectedHttpFailures.add(new URL(await page.locator(selector).getAttribute("href"), base).href);
      const staleResponse = page.waitForResponse(response => response.url().includes("/api/export/") && response.status() === 409);
      await page.locator(selector).click();
      await staleResponse;
      await page.waitForFunction(() => document.querySelector("#status").textContent.includes("Recalculate"));
      check(`${selector} rejects a changed profile visibly`, await page.locator("#status").textContent().then(text => text.includes("Recalculate")));
    }
    await page.request.post(`${base}/api/familiarity`, { data: { known_edges: [] } });
    // This wall time does not exist in New York due to the DST spring jump.
    await page.locator("#departure-at").fill("2027-03-14T02:30");
    await page.locator("#departure-at").dispatchEvent("change");
    await page.waitForFunction(() => document.querySelector("#status").textContent.includes("does not exist"));
    check("Nonexistent DST departure is rejected without stale results", await page.locator("#route-summary").isHidden());

    const eveningResponse = page.waitForResponse((response) => response.url().endsWith("/api/route") && response.request().postDataJSON()?.scenario === "evening");
    await page.locator('input[value="evening"]').check();
    const evening = await eveningResponse;
    await routeReady(page);
    const eveningRoute = await evening.json();
    check("Esplanade evening request returns a calculated route", evening.status() === 200 && eveningRoute.case_id === "central-esplanade" && eveningRoute.geometry.length > 1);
    check("Esplanade evening route uses lighting cost", eveningRoute.totals.lighting > 0);
    await screenshot(page, "desktop-public-evening.png");

    const privateAvailable = await page.locator('#case-select option[value="river-pub"]').count();
    const tilesBeforePrivate = tileRequests.length;
    if (privateAvailable) await page.locator("#case-select").selectOption("river-pub");
    else { await page.locator('input[value="day"]').check(); }
    await routeReady(page);
    if (privateAvailable) {
      const catalog = await page.request.get(`${base}/api/status`).then((response) => response.json());
      const candidates = catalog.cases.find((item) => item.id === "river-pub").selection.candidates.filter((item) => !item.unreachable);
      const nearest = candidates.reduce((best, item) => item.walking_distance_m < best.walking_distance_m ? item : best);
      check("Private journey selects verified pub independently", await page.locator("#destination-name").innerText() === nearest.name);
      check("Evening lighting term is positive", await page.locator("#cost-breakdown").innerText().then((text) => /Light inventory support\s+[1-9]/.test(text)));
      check("Private view sends no new tile requests by default", tileRequests.length === tilesBeforePrivate && !(await page.locator("#private-tiles").isChecked()));
      // Intercept opt-in tiles locally so this privacy test never sends the private
      // viewport to a third party. Only the request gating is under test here.
      await page.route("https://tile.openstreetmap.org/**", (request) => request.fulfill({ contentType: "image/png", body: Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a1ioAAAAASUVORK5CYII=", "base64") }));
      const optedTile = page.waitForRequest((request) => request.url().startsWith("https://tile.openstreetmap.org/"));
      await page.locator("#private-tiles").check();
      await optedTile;
      check("Private basemap requires explicit opt-in", tileRequests.length > tilesBeforePrivate);
      await page.locator("#private-tiles").uncheck();
      check("Local OSM attribution remains without remote tiles", await page.locator(".leaflet-control-attribution").textContent().then((text) => text.includes("OSM contributors")));
      await page.unroute("https://tile.openstreetmap.org/**");
    }
    for (const selector of ["#geojson-export", "#csv-export"]) {
      const downloadPromise = page.waitForEvent("download");
      await page.locator(selector).click();
      const download = await downloadPromise;
      check(`${selector} download succeeds`, !(await download.failure()));
    }
    if (!(await page.locator("#segment-details").evaluate((node) => node.open))) await page.locator("#segment-details summary").click();
    await page.locator("#segment-list button").first().click();
    await page.waitForSelector("#inspector:not([hidden])");
    await page.locator("#flag-note").fill("Browser QA only: verify local flag persistence without editing source evidence.");
    await page.locator('#flag-form button').click();
    await page.waitForFunction(() => document.querySelector("#flag-status").textContent.startsWith("Saved locally"));
    check("Local review flag saves", await page.locator("#flag-status").innerText().then((text) => text.includes("Source evidence and routing were not changed")));
    await page.locator("#sources-button").click();
    check("Saved observations remain readable", await page.locator("#source-list").innerText().then((text) => text.includes("Browser QA only")));
    await page.locator("#close-sources").click();
    let releaseFlag;
    const flagGate = new Promise((resolve) => { releaseFlag = resolve; });
    await page.route("**/api/flags", async (request) => { await flagGate; await request.continue(); });
    const flagRequested = page.waitForRequest((request) => request.url().endsWith("/api/flags"));
    await page.locator("#flag-note").fill("Browser QA delayed flag confirmation belongs to the submitted segment.");
    await page.locator("#flag-form button").click();
    await flagRequested;
    const previousId = await page.locator("#edge-id").textContent();
    await page.locator("#segment-list button").nth(1).click();
    await page.waitForFunction((id) => document.querySelector("#edge-id").textContent !== id, previousId);
    const flagReturned = page.waitForResponse((response) => response.url().endsWith("/api/flags"));
    releaseFlag();
    await flagReturned;
    await page.evaluate(() => new Promise(requestAnimationFrame));
    check("Flag confirmation cannot attach to a later edge selection", !(await page.locator("#flag-status").textContent()).startsWith("Saved locally"));
    await page.unroute("**/api/flags");
    await page.locator("#close-inspector").click();
    await screenshot(page, "desktop-private-local-only.png");

    const mobile = await browser.newContext({ viewport: { width: 375, height: 812 }, hasTouch: true, isMobile: true });
    const mobilePage = await mobile.newPage();
    observe(mobilePage);
    await mobilePage.goto(base, { waitUntil: "domcontentloaded" });
    await routeReady(mobilePage);
    check("375px touch layout has no horizontal overflow", await mobilePage.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    check("Mobile map has useful height", await mobilePage.locator("#map").evaluate((node) => node.getBoundingClientRect().height >= 500));
    await mobilePage.locator("#segment-details summary").click();
    await mobilePage.locator("#segment-list button").first().tap();
    await mobilePage.waitForSelector("#inspector:not([hidden])");
    await mobilePage.locator("#mark-familiar").tap();
    await mobilePage.waitForFunction(() => document.querySelector("#profile-state").textContent.includes("familiarity active"));
    check("Touch selection and familiarity work", await mobilePage.locator("#route-summary").isVisible());
    await mobilePage.locator("#sources-button").click();
    check("Mobile source dialog fits viewport", await mobilePage.locator("#sources-dialog").evaluate((node) => node.getBoundingClientRect().width <= innerWidth));
    await mobilePage.keyboard.press("Escape");
    await screenshot(mobilePage, "mobile-public.png");

    // Disable the optional external basemap and verify the local route still works.
    const offlineTiles = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    await offlineTiles.route("https://tile.openstreetmap.org/**", (route) => route.abort("failed"));
    const fallback = await offlineTiles.newPage();
    await fallback.goto(base, { waitUntil: "domcontentloaded" });
    await routeReady(fallback);
    await fallback.waitForSelector("#map-notice:not([hidden])");
    check("Local graph works without external basemap", await fallback.locator("#route-summary").isVisible());
    await screenshot(fallback, "basemap-fallback.png");
    check("No unexpected page/console errors", report.console_errors.length === 0);
    check("No unexpected network failures", report.failed_requests.length === 0);
    report.result = "pass";
  } catch (error) {
    report.result = "fail";
    report.error = error.stack;
    throw error;
  } finally {
    if (browser) await browser.close();
    server.child.kill();
    await fs.rm(stateFile, { force: true });
    report.finished_utc = new Date().toISOString();
    await fs.writeFile(path.join(output, "browser-qa.json"), JSON.stringify(report, null, 2));
    console.log(JSON.stringify({ result: report.result, checks: report.checks.length, initial_route_ready_ms: report.initial_route_ready_ms, errors: report.console_errors, network_failures: report.failed_requests, report: path.join(output, "browser-qa.json") }));
  }
}

main().catch((error) => { console.error(error.message); process.exitCode = 1; });

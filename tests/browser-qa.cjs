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

/** Record browser errors and failed responses, with expected 409 policy holds separate. */
function observe(page) {
  page.on("pageerror", (error) => report.console_errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error" && !message.text().includes("409 (Conflict)")) report.console_errors.push(message.text());
  });
  page.on("requestfailed", (request) => report.failed_requests.push({ url: request.url(), failure: request.failure() }));
  page.on("response", (response) => {
    if (response.status() >= 400 && !(response.status() === 409 && response.url().endsWith("/api/route"))) report.failed_requests.push({ url: response.url(), status: response.status() });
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

/** Run both real journeys, evidence interactions, exports, policy hold and mobile. */
async function main() {
  await fs.mkdir(output, { recursive: true });
  const server = startServer();
  let browser;
  try {
    await server.ready;
    browser = await playwright.chromium.launch({ headless: true, ...(process.env.NAV_INSPECTOR_BROWSER_CHANNEL ? { channel: process.env.NAV_INSPECTOR_BROWSER_CHANNEL } : {}) });
    const desktop = await browser.newContext({ viewport: { width: 1280, height: 900 }, acceptDownloads: true });
    const page = await desktop.newPage();
    observe(page);
    const started = Date.now();
    const response = await page.goto(base, { waitUntil: "domcontentloaded" });
    await routeReady(page);
    report.initial_route_ready_ms = Date.now() - started;
    check("Desktop page returns HTTP 200", response.status() === 200);
    check("Default case is the public Central journey", await page.locator("#case-select").inputValue() === "central-esplanade");
    check("Default scenario is day", await page.locator('input[value="day"]').isChecked());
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
    await page.locator("#mark-familiar").click();
    await page.waitForFunction(() => document.querySelector("#profile-state").textContent.includes("familiarity active"));
    check("Familiarity recalculates one recommendation", await page.locator("#route-minutes").isVisible());
    await page.locator("#clear-familiarity").click();
    await page.waitForFunction(() => document.querySelector("#profile-state").textContent.includes("Familiarity inactive"));

    await page.locator('input[value="evening"]').check();
    await page.waitForFunction(() => document.querySelector("#status").textContent.includes("held"));
    check("Evening destination hold clears the old route", await page.locator("#route-summary").isHidden());

    await page.locator("#case-select").selectOption("river-pub");
    await routeReady(page);
    check("Private journey selects verified pub independently", await page.locator("#destination-name").innerText() === "The Plough and Stars");
    check("Evening lighting term is positive", await page.locator("#cost-breakdown").innerText().then((text) => /Light inventory support\s+[1-9]/.test(text)));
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
    await page.locator("#close-inspector").click();
    await screenshot(page, "desktop-private-local-only.png");

    const mobile = await browser.newContext({ viewport: { width: 375, height: 812 }, hasTouch: true, isMobile: true });
    const mobilePage = await mobile.newPage();
    observe(mobilePage);
    await mobilePage.goto(base, { waitUntil: "domcontentloaded" });
    await routeReady(mobilePage);
    check("375px touch layout has no horizontal overflow", await mobilePage.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    check("Mobile map has useful height", await mobilePage.locator("#map").evaluate((node) => node.getBoundingClientRect().height >= 500));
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

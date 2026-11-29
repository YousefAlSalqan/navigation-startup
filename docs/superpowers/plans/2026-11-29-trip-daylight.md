# Trip-aware Daylight Implementation Plan

> **For agentic workers:** Use native inline execution, preserving the founder's existing execution authorization. Follow the tasks in order, then obtain one fresh read-only review. The founder requested detailed enduring decisions and commits, so retain this plan and the development record.

**Goal:** Apply the strongest predicted twilight/night influence to an entire walk, using its actual coordinates, departure instant and physical duration.

**Architecture:** Keep the graph and A* core unchanged. Predict a daylight recommendation, sample solar position along its timed geometry, then rerun with one fixed whole-route night factor. If the changed recommendation encounters stronger darkness, conservatively rerun at full night rather than oscillating or claiming a globally optimal time-dependent search.

**Tech Stack:** Existing Python 3.12 standard library, NOAA/Meeus solar-position equations, existing HTTP API and Leaflet UI. No remote solar service or new runtime dependency.

**Spec:** Founder clarification on November 29, 2026 and the amendment recorded in `docs/engineering-decisions.md`. A 20-minute walk whose final 10 minutes enter twilight must receive night influence over the whole route. The example does not impose a minimum 10-minute overlap.

## Global Constraints

- Daylight lighting influence stays exactly zero. Full-night historical preference is 2x its daytime contribution, an explicitly uncalibrated assistant choice. Twilight interpolates both contributions.
- Twilight starts at the conventional apparent sunset threshold, geometric solar-centre elevation -0.833 degrees, and reaches full weighting at civil dusk, -6 degrees. Use UTC-aware instants and coordinates, never a fixed wall-clock hour.
- Use the maximum sampled factor over the predicted walk on every edge. Preserve physical ETA separately. Maximum three A* searches, with no waiting, time-expanded graph or arrival-time mutation inside A*.
- Keep manual day/evening API compatibility. Label them browser test overrides and default the browser to automatic. Omitted API scenario remains day for existing clients.
- Preserve source snapshots, graph/access, selected destinations, private origin, saved familiarity/notes, standard-library runtime and loopback privacy. Do not refresh sources or publish residential geometry.

## Review Focus

- A journey starts in daylight and enters twilight during its last half. Every segment must receive the same nonzero night factor.
- A rerouted walk extends further into darkness. Its effective factor must never undershoot its sampled darkness, and searches must terminate.
- UTC and explicit local offsets represent the same instant, including seasonal DST changes. Reject naive or malformed timestamps.
- Route, per-edge inspection and CSV/GeoJSON exports use the same resolved factor, not a fresh current-time decision.
- Solar calculations must handle longitude, leap years and sunrise direction, and use independently checked summer/winter reference observations. Weather and street shade are not inferred.

## Task 1: solar context and evidence objective

**Files:** Create `inspector/daylight.py`, `tests/test_daylight.py`. Modify `inspector/evidence.py` and `tests/test_evidence.py`.

**Interfaces:** `parse_departure(value) -> aware UTC datetime`, `solar_elevation(point, instant) -> degrees`, `route_daylight(route, departure) -> context dict`. Extend `Evidence.cost/breakdown` with keyword `night_factor=None`, preserving current positional callers.

- [x] Write and observe failing tests for full-night historical amplification, zero daylight lighting, intermediate factor contributions, invalid factors, solar location/season/offset behavior and a walk crossing twilight.
- [x] Implement NOAA/Meeus geometry with transparent constants, UTC normalization and input validation. Route geometry contains one vertex more than timed parts. Sample existing vertices, reporting the maximum step and first twilight sample honestly.
- [x] Make the whole-route scalar interpolate historical multiplier from 1 to 2 and lighting from 0 to full. Keep source records, surface and familiarity unchanged. Update model identity.
- [x] Run affected checks and the full suite. Commit the checked calculation/scoring unit with detailed intent and limits.

## Task 2: bounded automatic routing and HTTP contracts

**Files:** Modify `inspector/build.py`, `inspector/server.py`, `tests/test_build.py`, `tests/test_server.py`.

**Interfaces:** Add optional `departure_at` to `route_case`, accept `scenario=auto`, return resolved `scenario` plus `requested_scenario` and `temporal`. Allow resolved `night_factor` in edge inspection/exports. Include daylight code in build validation.

- [x] Add failing integration tests using actual synthetic graph search. Pin a daylight baseline and a timed crossing whose initial segments also receive lighting/crime effects. Test the conservative fallback and malformed request handling.
- [x] Reuse the day search when factor is zero. Otherwise use a fixed factor in a second search. If its actual timed geometry implies a greater factor, use full night for a third and final search. Preserve A*/Dijkstra parity under that final fixed objective. This policy is conservative and is not a claim of global optimality across route-dependent temporal objectives.
- [x] Thread the effective factor through segment totals, edge inspection and exports. Never use report timestamps as incident occurrence times. Forced overrides are explicit and have no inferred departure time.
- [x] Run affected and full tests. Commit the checked orchestration/contracts.

## Task 3: departure controls and engineering record

**Files:** Modify `web/index.html`, `web/app.js`, `web/styles.css` only if needed, `tests/browser-qa.cjs`, README, decisions, data method, code guide and development ledger.

- [x] Add automatic mode and a native departure datetime control, labelled with the browser's timezone. Convert to an explicit UTC instant, reject nonexistent local times rather than silently shifting them, and show the resolved departure and factor.
- [x] Preserve manual overrides and existing privacy/layer/review flows. Pin route/edge/export queries to the resolved context. Keep source layer visibility separate from routing factors.
- [x] Add browser checks for automatic default, deterministic daytime and twilight departures, whole-route costs and export/edge consistency. Run actual desktop and touch-mobile interactions.
- [x] Document all new functions and decisions, especially the 2x preference choice, continuous solar factor, bounded conservative rerouting, sampling precision and unverified physical conditions.

## Task 4: real data replay, review and handoff

- [x] Rebuild from accepted cached sources without acquisition. Compare raw source, topology, case selection, private config and state fingerprints. Compare stable day outputs to the baseline. Record authorized evening/model changes.
- [x] Run the full unit/HTTP suite, JavaScript syntax checks, actual-data browser replay, A*/Dijkstra checks and public timed examples around seasonal twilight. Retain local evidence without exposing residential geometry.
- [x] Apply code-simplifier review to the changed scope, then obtain one fresh correctness/behavior review with the absolute baseline and skill references. Fix material findings and rerun affected checks.
- [x] Commit detailed changes, push the existing draft branch, restart only the verified owned local service and show the actual new behavior. No merge or cloud deployment.

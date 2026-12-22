# Verification plan

Use isolated PostgreSQL and an injected clock fixed at Friday 2026-12-18 12:00 Asia/Kolkata. Seed an active venue with ten seats and one AI workshop next Saturday at 15:00–16:00 local with one seat. Add a Sunday match only for ambiguity tests. Repeat with Saturday after 15:00 and Sunday after the final start to verify exclusions.

## §19 MVP
Admin creates and edits the workshop. Sign in as USER, filter events, open details, inspect availability, reserve through chat and verify confirmation against the roster. Ask a FAQ, cancel via UI, verify released seat and re-register. Assert duplicate and forbidden operations leave records unchanged.

## §20 split conversation
1. Login and start a fresh session.
2. Ask “Find an AI workshop this weekend.”
3. Verify search_events returns the seeded ID.
4. Ask “Register me for the available workshop.”
5. Verify check_venue_availability then register_participant with that ID and one committed row.
6. Ask “What is the cancellation policy?”
7. Verify search_event_policy returns a supported answer with correct filename and page, without writes.
8. Refresh dashboard and inspect event and registration as owner. Match the same run ID in admin activity and deny USER access.

## §21 single turn
Reset to isolated unregistered fixture. Send “Find an AI workshop this weekend and register me.” Assert intent, search_events, unique selection, check_venue_availability, register_participant, observed commit and accurate confirmation in order. Replay the request and count one row. Ambiguity must prompt selection. Sold-out, stale, timed-out and denied cases must never give false confirmation.

## §24 release checks in source order
1. Exercise signup, login, expired JWT and role escalation.
2. Verify admin event lifecycle and USER denial.
3. Test overlap, adjacency, capacity and venue retirement.
4. Race two last-seat requests, cancel and rebook.
5. Compare authorized tool traces and malformed argument rejection.
6. Run §21 and enforce loop limits.
7. Reindex all six PDFs twice, verify citations, unrelated queries and changed content.
8. Run §20 through Playwright on desktop and mobile.
9. Correlate redacted traces including failure and latency.
10. Run Pytest unit, integration, API, agent and retrieval suites plus Playwright. Separate live provider checks from doubles.
11. Build clean Docker stack, migrate, restart and check persistence and rollback. Verify cloud URL only after authorized deployment.


## Phase 7 browser checks

Build the production frontend with npm run build. From backend run `uv run python -m app.browser_test` with local PostgreSQL and Chrome available. The launcher creates an isolated database and starts test servers on ports 8191 and 3191. Check participant and administrator access, mobile layouts, registration, cancellation, profile edits, venue and event forms, policy citations and matching activity traces. See frontend/e2e/eventhub.spec.ts.

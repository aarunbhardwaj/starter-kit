# Demo

## Purpose

Show a local Shift Handoff Log driven over HTTP: record a warning, list recent notes newest-first, filter by severity, then export a markdown briefing for a window. Traceability is the three merged pull requests, the `Spec:` trailers on their implementation commits, and one named test per acceptance criterion.

## Approved acceptance criteria to demonstrate

- AC-HANDOFF-CREATE-1 — valid payload persisted with id
- AC-HANDOFF-CREATE-2 — missing fields rejected without storing
- AC-HANDOFF-CREATE-3 — invalid severity rejected without storing
- AC-HANDOFF-LIST-1 — default recent list
- AC-HANDOFF-LIST-2 — severity filter
- AC-HANDOFF-LIST-3 — malformed time parameter rejected
- AC-HANDOFF-EXPORT-1 — window export content
- AC-HANDOFF-EXPORT-2 — empty window returns an empty briefing

The UI task is out of scope for this window, so no UI criteria are claimed.

## Demo notes

Prerequisites: a venv with `requirements.txt` installed, and an empty `data/` directory. Start the service with the command in `DEPLOY.md`; it listens on `http://127.0.0.1:8000`.

1. `GET /health` returns `{"status":"ok"}`. Confirms the process is up before any claim is made.
2. `curl -X POST http://127.0.0.1:8000/handoffs -H 'Content-Type: application/json' -d '{"author_id":"alex","severity":"warning","summary":"Deploy pending for the payments service"}'` returns 201 with an `id` (AC-HANDOFF-CREATE-1).
3. Repeat step 2 with `"severity":"critical"` and a different summary so the list has mixed severity (AC-HANDOFF-CREATE-1).
4. `curl -X POST .../handoffs -d '{"author_id":"alex","severity":"warning"}'` without `summary` returns 400 (AC-HANDOFF-CREATE-2).
5. `curl -X POST .../handoffs -d '{"author_id":"alex","severity":"urgent","summary":"x"}'` returns 400 (AC-HANDOFF-CREATE-3).
6. `curl http://127.0.0.1:8000/handoffs` shows both rows newest-first (AC-HANDOFF-LIST-1). After steps 4 and 5 the count is still 2, which proves the rejections stored nothing.
7. `curl "http://127.0.0.1:8000/handoffs?severity=warning"` returns only the warning row (AC-HANDOFF-LIST-2).
8. `curl "http://127.0.0.1:8000/handoffs?since=not-a-timestamp"` returns 400 (AC-HANDOFF-LIST-3).
9. `curl "http://127.0.0.1:8000/handoffs/briefing?since=2026-12-22T00:00:00Z&until=2026-12-23T00:00:00Z"` returns `text/markdown` with one `- ` bullet per in-window row (AC-HANDOFF-EXPORT-1).
10. Repeat step 9 with a 2027 window: the title and period are present with zero bullets (AC-HANDOFF-EXPORT-2).
11. Open one merged pull request and show the `Spec:` trailers on the implementation commit, plus the matching test name for each AC.

If a step fails live, say which AC is blocked rather than claiming coverage that was not shown.

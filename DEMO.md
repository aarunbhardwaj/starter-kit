# Demo

## Purpose

Show a local Shift Handoff Log: record a warning from the page, list recent notes with a severity filter, then export a markdown briefing for a short window. Traceability is the four merged pull requests and the `Spec:` trailers on their implementation commits.

## Approved acceptance criteria to demonstrate

- AC-HANDOFF-CREATE-1 — valid payload persisted with id
- AC-HANDOFF-CREATE-2 — missing fields rejected without storing
- AC-HANDOFF-CREATE-3 — invalid severity rejected without storing
- AC-HANDOFF-LIST-1 — default recent list
- AC-HANDOFF-LIST-2 — severity filter
- AC-HANDOFF-LIST-3 — malformed time parameter rejected
- AC-HANDOFF-EXPORT-1 — window export content
- AC-HANDOFF-EXPORT-2 — empty window returns an empty briefing
- AC-HANDOFF-UI-1 — create from the page
- AC-HANDOFF-UI-2 — list rendered on the page

## Demo notes

Prerequisites: a venv with `requirements.txt` installed, and an empty `data/` directory. Start the service with the command in `DEPLOY.md`; it listens on `http://127.0.0.1:8000`.

1. Open `http://127.0.0.1:8000/`. Submit `alex` / `warning` / "Deploy pending for the payments service". The row appears in the list below the form (AC-HANDOFF-UI-1, AC-HANDOFF-UI-2).
2. Add two more rows with `curl` so the list has mixed severity: one `critical`, one `info` (AC-HANDOFF-CREATE-1).
3. `curl http://127.0.0.1:8000/handoffs` and show newest-first ordering (AC-HANDOFF-LIST-1).
4. `curl "http://127.0.0.1:8000/handoffs?severity=warning"` and show only the warning row (AC-HANDOFF-LIST-2).
5. `curl "http://127.0.0.1:8000/handoffs?since=not-a-timestamp"` and show the 400 (AC-HANDOFF-LIST-3).
6. `curl "http://127.0.0.1:8000/handoffs/briefing?since=2026-12-21T00:00:00Z&until=2026-12-22T00:00:00Z"` and show the markdown bullets (AC-HANDOFF-EXPORT-1).
7. Repeat step 6 with a window in 2027 and show the title and period with no bullets (AC-HANDOFF-EXPORT-2).
8. Open one merged pull request and show the `Spec:` trailers on the implementation commit.

If a step fails live, say which AC is blocked rather than claiming coverage that was not shown.

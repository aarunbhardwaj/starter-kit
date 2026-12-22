# List and filter handoffs

## Status

approved

## Intent

The next person starting a shift needs to see what happened before they arrived. They ask for recent handoffs, optionally narrowed to one severity or to a time window, and get them newest-first.

## Requirements

- REQ-HANDOFF-LIST-1 Query stored handoffs newest-first, optionally filtered by severity and by a `since` / `until` instant, and reject malformed parameters without returning HTTP 500.

## Acceptance criteria

- AC-HANDOFF-LIST-1 A `GET /handoffs` with no parameters returns HTTP 200 and at most the documented default limit of 20 rows, ordered newest-first by `created_at`.
- AC-HANDOFF-LIST-2 A `GET /handoffs?severity=warning` returns HTTP 200 and every returned row has `severity` equal to `warning`, while a row stored with a different severity is absent from the response.
- AC-HANDOFF-LIST-3 A `GET /handoffs?since=not-a-timestamp` returns HTTP 400 with a JSON body, not HTTP 500.

Each criterion names one observable request, one observable status code, and one countable property of the response.

## Contract

`GET /handoffs`

Optional query parameters:

- `limit` — integer, 1 to 100, default 20
- `severity` — `info`, `warning`, or `critical`
- `since` — ISO-8601 instant, inclusive lower bound on `created_at`
- `until` — ISO-8601 instant, inclusive upper bound on `created_at`

Rows are ordered by `created_at` descending, then `id` descending as a stable tiebreak. A `limit` outside 1 to 100, an unknown `severity`, a malformed instant, or a `since` later than `until` returns HTTP 400.

## Out of scope

Creating handoffs, exporting briefings, the UI, pagination cursors, and full-text search.

## Open questions

None.

## Amendments

2026-12-22 — Approved for this event window after review against the implemented tests.

# List and filter handoffs

## Status

approved

## Intent

The next teammate lists recent handoffs, newest first, and can narrow the list by severity or by a time window before reading a briefing.

## Requirements

- REQ-HANDOFF-LIST-1 Query stored handoffs newest-first with an optional time window and optional severity filter.

## Acceptance criteria

- AC-HANDOFF-LIST-1 With three stored rows and no query parameters, `GET /handoffs` returns HTTP 200 with at most 20 rows ordered by `created_at` descending.
- AC-HANDOFF-LIST-2 With rows of mixed severity stored, `GET /handoffs?severity=warning` returns HTTP 200 and every returned row has `severity` equal to `warning`, while a row of another severity is absent.
- AC-HANDOFF-LIST-3 `GET /handoffs?since=not-a-timestamp` returns HTTP 400 and the response body is not an HTTP 500 server error.

Each criterion names one request, one status code, and one observable property of the response, so a single test can assert it without interpretation.

## Contract

`GET /handoffs`

Query parameters, all optional:

- `limit` — integer from 1 to 100. Default 20.
- `severity` — `info`, `warning`, or `critical`.
- `since` — inclusive ISO-8601 timestamp.
- `until` — inclusive ISO-8601 timestamp.

Results are ordered by `created_at` descending, then `id` descending. A bad timestamp, an inverted window (`since` after `until`), or an unknown severity returns HTTP 400.

## Out of scope

Pagination cursors, full-text search, and briefing export.

## Open questions

None.

## Amendments

2026-12-21 — Initial approved contract for this event window.

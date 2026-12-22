# Export shift briefing

## Status

approved

## Intent

Before a shift starts, the incoming teammate wants one short readable document covering a time window rather than a raw list. The service renders the handoffs in that window as a markdown briefing.

## Requirements

- REQ-HANDOFF-EXPORT-1 Render a markdown briefing for a caller-supplied `since` / `until` window, including the case where the window contains no handoffs.

## Acceptance criteria

- AC-HANDOFF-EXPORT-1 A `GET /handoffs/briefing?since=<iso>&until=<iso>` covering a window that contains two stored handoffs returns HTTP 200 with `Content-Type` beginning `text/markdown`, and the body contains exactly two lines beginning `- `, each containing that handoff's severity and summary.
- AC-HANDOFF-EXPORT-2 A `GET /handoffs/briefing` for a window containing no handoffs returns HTTP 200, the body contains the `# Shift briefing` title and the requested period, and the body contains zero lines beginning `- `.

Each criterion names one observable request, one observable status code, and one countable property of the body. The empty-window case asserts a successful response with an empty bullet set rather than an error.

## Contract

`GET /handoffs/briefing`

Required query parameters:

- `since` — ISO-8601 instant, inclusive lower bound on `created_at`
- `until` — ISO-8601 instant, inclusive upper bound on `created_at`

Response is `text/markdown`. The document opens with a `# Shift briefing` heading and a period line naming both bounds, then one `- ` bullet per handoff in the window in newest-first order. A missing parameter, a malformed instant, or a `since` later than `until` returns HTTP 400.

## Out of scope

JSON export format, PDF or HTML rendering, scheduling or emailing briefings, creating and listing handoffs, and the UI.

## Open questions

None.

## Amendments

2026-12-22 — Approved for this event window after review against the implemented tests.

# Minimal handoff UI

## Status

approved

## Intent

A single page lets a teammate submit the same fields as create and see the recent list from the list API. This stretch task is not required for the core demo.

## Requirements

- REQ-HANDOFF-UI-1 Provide a minimal page that creates a handoff and shows recent rows.

## Acceptance criteria

- AC-HANDOFF-UI-1 Loading the page and submitting author, severity, and summary issues a `POST /handoffs` that returns HTTP 201, and the new summary appears in the page's list.
- AC-HANDOFF-UI-2 Loading the page renders one row in the list for each row that `GET /handoffs` returns, using the same field values.

Each criterion ties one page interaction to one observable API call and one observable DOM outcome.

## Contract

`GET /` serves one HTML document containing a create form and a list region. The document references no external assets and no build step.

## Out of scope

Authentication, styling systems, offline support, and client-side routing.

## Open questions

None.

## Amendments

2026-12-21 — Initial approved contract for this event window.

# Create handoff entry

## Status

approved

## Intent

A teammate ending a focus block records who they are, how severe the note is, and a short summary. The service stores the note with a UTC timestamp and returns a stable id so the list and export features can find it later.

## Requirements

- REQ-HANDOFF-CREATE-1 Store a handoff record with author id, UTC timestamp, severity, summary, and a stable id.
- REQ-HANDOFF-CREATE-2 Validate the payload before storage. Reject incomplete or illegal payloads without writing a partial row.

## Acceptance criteria

- AC-HANDOFF-CREATE-1 A `POST /handoffs` with `author_id`, `severity`, and `summary` all valid returns HTTP 201, the body contains a non-empty `id`, and a direct read of the `handoffs` table returns exactly one row whose `id` matches that response.
- AC-HANDOFF-CREATE-2 A `POST /handoffs` omitting `summary` returns HTTP 400 and the stored row count is unchanged at 0.
- AC-HANDOFF-CREATE-3 A `POST /handoffs` with `severity` set to `urgent` returns HTTP 400 and the stored row count is unchanged at 0.

Each criterion names one observable request, one observable status code, and one observable storage effect. Row-count assertions make the rejection criteria falsifiable rather than descriptive.

## Contract

`POST /handoffs`

Required JSON fields:

- `author_id` — non-empty string, max 80 characters
- `severity` — `info`, `warning`, or `critical`
- `summary` — non-empty string, max 500 characters

The server sets `created_at` to the current UTC time. Success returns HTTP 201 with `id`, `author_id`, `created_at`, `severity`, and `summary`. Validation failures return HTTP 400 with an error message and do not insert a row.

## Out of scope

Accounts, authentication, the list endpoint, the export endpoint, and the UI. Editing or deleting a stored handoff.

## Open questions

None.

## Amendments

2026-12-21 — Initial approved contract for this event window.

2026-12-21 — Review amendment for PR #4. AC-HANDOFF-CREATE-1 previously required a readback via `GET /handoffs`, but this spec declares the list endpoint out of scope, so the criterion depended on Task 2 and was not independently verifiable. AC-1 now reads the `handoffs` table directly, which Task 1 owns. No requirement was added or removed.

# Implementation plan

## Summary

A single-process FastAPI service stores shift handoff notes in SQLite and exposes create, list/filter, and markdown briefing export on localhost. Teammates record end-of-shift state; the next person reads a short briefing. The only client is HTTP (curl). Persistence is one SQLite file at `data/handoffs.db`.

```text
Client -> FastAPI -> SQLite (data/handoffs.db)
```

## Plan items

- Persist and validate a handoff record, with a stable id and rejection that writes no row (REQ-HANDOFF-CREATE-1, REQ-HANDOFF-CREATE-2)
- Query handoffs newest-first with optional severity and time-window filters, rejecting malformed parameters (REQ-HANDOFF-LIST-1)
- Render a markdown briefing for a caller-supplied window, including the empty-window case (REQ-HANDOFF-EXPORT-1)
- Verify each deliverable with one named test per acceptance criterion (AC-HANDOFF-CREATE-1, AC-HANDOFF-CREATE-2, AC-HANDOFF-CREATE-3, AC-HANDOFF-LIST-1, AC-HANDOFF-LIST-2, AC-HANDOFF-LIST-3, AC-HANDOFF-EXPORT-1, AC-HANDOFF-EXPORT-2)

## Architecture

Client -> API -> Storage, one process on localhost. No external services and no credentials. The UI is out of scope for this window; the demo drives the HTTP contract directly.

## Traceability

| Plan item | REQ | AC | Task | Test |
| --- | --- | --- | --- | --- |
| Persist and validate | REQ-HANDOFF-CREATE-1, REQ-HANDOFF-CREATE-2 | AC-HANDOFF-CREATE-1, AC-HANDOFF-CREATE-2, AC-HANDOFF-CREATE-3 | Task 1 | tests/test_create.py |
| Query and filter | REQ-HANDOFF-LIST-1 | AC-HANDOFF-LIST-1, AC-HANDOFF-LIST-2, AC-HANDOFF-LIST-3 | Task 2 | tests/test_list.py |
| Briefing export | REQ-HANDOFF-EXPORT-1 | AC-HANDOFF-EXPORT-1, AC-HANDOFF-EXPORT-2 | Task 3 | tests/test_export.py |

This table asserts planned coverage only. It does not assert that verification has run.

## Backlog order

1. Task 1 — Create (`handoff/task1-create`)
2. Task 2 — List and filter (`handoff/task2-list`)
3. Task 3 — Export briefing (`handoff/task3-export`)

## Branch policy

Feature work uses `handoff/task{N}-{slug}` from latest `main`. One task, one branch, one pull request. `main` receives approved specs, plan, and evaluation rows only.

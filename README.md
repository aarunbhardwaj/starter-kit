# Shift Handoff Log

A minimal service where a teammate ending a shift records a note, and the next teammate reads a short briefing. Built as a spec-driven exercise: the specs, registrations, and pull requests are the point, not the line count.

## Run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn handoff.main:app --host 127.0.0.1 --port 8000
```

`scripts/run.sh` does the same with reload enabled. See `DEPLOY.md` for verification and rollback.

## Test

```bash
.venv/bin/pytest -q
```

Against a running server, `BASE=http://127.0.0.1:8000 ./scripts/smoke.sh` exercises every acceptance criterion over HTTP.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Liveness probe |
| POST | `/handoffs` | Store a handoff, returns 201 with a stable id |
| GET | `/handoffs` | List newest-first, filter by `severity`, `since`, `until`, `limit` |
| GET | `/handoffs/briefing` | Markdown briefing for a `since` / `until` window |

## Specs

| Spec | Requirements | Acceptance criteria |
| --- | --- | --- |
| `specs/handoff-create.md` | REQ-HANDOFF-CREATE-1/2 | AC-HANDOFF-CREATE-1/2/3 |
| `specs/handoff-list.md` | REQ-HANDOFF-LIST-1 | AC-HANDOFF-LIST-1/2/3 |
| `specs/handoff-export.md` | REQ-HANDOFF-EXPORT-1 | AC-HANDOFF-EXPORT-1/2 |

Each acceptance criterion has one test named after it, so the mapping is greppable:

```bash
grep -rn "AC-HANDOFF" tests/
```

`specs/plan.md` holds the traceability table and the branch policy. `EVAL.md` records each task and its registration id. The UI task is out of scope for this window.

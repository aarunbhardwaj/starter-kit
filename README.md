# Shift Handoff Log

A local service for the state that gets lost between shifts. Teammates record end-of-shift notes; the next person lists, filters, and exports a short briefing instead of reading back through chat.

## What it does

- `POST /handoffs` records a note with author, UTC timestamp, severity (`info`, `warning`, `critical`), and a bounded summary.
- `GET /handoffs` lists notes newest-first, with optional severity and time-window filters.
- `GET /handoffs/briefing` renders a markdown briefing for a caller-supplied window.
- `GET /` serves a single page that creates a handoff and shows recent rows.

One process, SQLite storage at `data/handoffs.db`, no external services.

## Run it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn handoff.main:app --host 127.0.0.1 --port 8000
```

Then open `http://127.0.0.1:8000/`. See `DEPLOY.md` for the smoke path and `DEMO.md` for the walkthrough.

## Test it

```bash
.venv/bin/pytest -q
```

## Layout

| Path | Purpose |
| --- | --- |
| `specs/` | Approved specs with `REQ-`/`AC-` ids, plus the plan traceability matrix |
| `EVAL.md` | One row per task with its registered task id |
| `handoff/` | FastAPI app: models, SQLite store, routes, single-page UI |
| `tests/` | One named test per acceptance criterion |
| `capture/`, `.githooks/` | Event collection helpers; not part of the service |

# Deploy

## Deployment target

Local machine only. One process listens on `http://127.0.0.1:8000`. SQLite data lives in `data/handoffs.db`, created on first request. No hosted environment, no external services, and no credentials.

## Workflow

From the repository root:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn handoff.main:app --host 127.0.0.1 --port 8000
```

`scripts/run.sh` starts the same server with reload enabled.

## Verification

Run these after the process is up. `scripts/smoke.sh` performs exactly this sequence against a live server.

- `GET /health` returns `{"status":"ok"}`.
- `POST /handoffs` with `author_id`, `severity` (`info`, `warning`, or `critical`), and `summary` returns 201 and an `id`.
- `POST /handoffs` without `summary`, or with `severity: "urgent"`, returns 400 and stores nothing.
- `GET /handoffs` returns newest first; `GET /handoffs?severity=warning` keeps only that severity; `GET /handoffs?since=not-a-timestamp` returns 400.
- `GET /handoffs/briefing?since=<iso>&until=<iso>` returns `text/markdown` with one bullet per in-window row, and the same title and period with no bullets when the window is empty.
- `GET /` returns the single page and renders one row per stored handoff.
- `.venv/bin/pytest -q` passes before the process is considered ready.

To run the scripted path against a server on another port:

```bash
BASE=http://127.0.0.1:8000 ./scripts/smoke.sh
```

## Rollback

Stop the uvicorn process. To drop stored notes, delete `data/handoffs.db` and restart; the table is recreated on the first request. There is no remote release to roll back.

## Linked acceptance criteria

- AC-HANDOFF-CREATE-1 — create persists an id
- AC-HANDOFF-CREATE-2 — missing fields rejected without storing
- AC-HANDOFF-CREATE-3 — invalid severity rejected without storing
- AC-HANDOFF-LIST-1 — default recent list
- AC-HANDOFF-LIST-2 — severity filter
- AC-HANDOFF-LIST-3 — malformed time parameter rejected
- AC-HANDOFF-EXPORT-1 — briefing for a valid window
- AC-HANDOFF-EXPORT-2 — empty window briefing
- AC-HANDOFF-UI-1 — create from the page
- AC-HANDOFF-UI-2 — list on the page

"""HTTP routes for the handoff service."""

import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import Response

from handoff.models import Handoff, HandoffCreate
from handoff.store import connect, init_db, insert_handoff, query_handoffs

router = APIRouter()
SEVERITIES = {"info", "warning", "critical"}
DEFAULT_LIMIT = 20


def get_conn(request: Request):
    """Yield a per-request connection bound to the app's database path."""
    path: Path = request.app.state.db_path
    conn = connect(path)
    init_db(conn)
    try:
        yield conn
    finally:
        conn.close()


@router.get("/health")
def health() -> dict[str, str]:
    """Liveness probe used by DEPLOY.md smoke checks."""
    return {"status": "ok"}


@router.post("/handoffs", status_code=201)
def create_handoff(
    payload: HandoffCreate,
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
) -> Handoff:
    """Store a validated handoff (REQ-HANDOFF-CREATE-1, REQ-HANDOFF-CREATE-2)."""
    return insert_handoff(conn, payload)


def parse_instant(value: str) -> datetime:
    """Parse an ISO-8601 instant, rejecting anything malformed with a 400.

    A ``+`` offset arrives as a space when the caller does not percent-encode
    the query string, so ``2026-12-22T00:00:00+00:00`` reaches us as
    ``2026-12-22T00:00:00 00:00``. Both forms are valid ISO-8601 and both must
    parse; only the trailing offset position is repaired, so a genuinely
    malformed value still fails.
    """
    candidate = value.strip()
    head, sep, tail = candidate.rpartition(" ")
    if sep and len(tail) == 5 and tail[2] == ":" and tail[:2].isdigit() and tail[3:].isdigit():
        candidate = f"{head}+{tail}"
    try:
        parsed = datetime.fromisoformat(candidate.replace("Z", "+00:00"))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="invalid time parameter") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


@router.get("/handoffs")
def list_handoffs(
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
    limit: int = DEFAULT_LIMIT,
    severity: str | None = None,
    since: str | None = None,
    until: str | None = None,
) -> list[Handoff]:
    """List handoffs newest-first with optional filters (REQ-HANDOFF-LIST-1)."""
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=400, detail="invalid limit")
    if severity is not None and severity not in SEVERITIES:
        raise HTTPException(status_code=400, detail="invalid severity")
    since_at = parse_instant(since) if since is not None else None
    until_at = parse_instant(until) if until is not None else None
    if since_at is not None and until_at is not None and since_at > until_at:
        raise HTTPException(status_code=400, detail="invalid time window")
    return query_handoffs(
        conn,
        limit=limit,
        severity=severity,
        since=since_at,
        until=until_at,
    )


def render_briefing(rows: list[Handoff], since: datetime, until: datetime) -> str:
    """Render the markdown briefing body (REQ-HANDOFF-EXPORT-1)."""
    lines = [
        "# Shift briefing",
        "",
        f"Period: {since.isoformat()} to {until.isoformat()}",
        "",
    ]
    for row in rows:
        lines.append(
            f"- **{row.severity}** {row.summary} ({row.author_id}, {row.created_at.isoformat()})"
        )
    text = "\n".join(lines)
    if not text.endswith("\n"):
        text += "\n"
    return text


@router.get("/handoffs/briefing")
def export_briefing(
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
    since: str | None = None,
    until: str | None = None,
) -> Response:
    """Return a markdown briefing for the window (REQ-HANDOFF-EXPORT-1)."""
    if since is None or until is None:
        raise HTTPException(status_code=400, detail="since and until are required")
    since_at = parse_instant(since)
    until_at = parse_instant(until)
    if since_at > until_at:
        raise HTTPException(status_code=400, detail="invalid time window")
    rows = query_handoffs(conn, limit=10000, since=since_at, until=until_at)
    body = render_briefing(rows, since_at, until_at)
    return Response(content=body, media_type="text/markdown")

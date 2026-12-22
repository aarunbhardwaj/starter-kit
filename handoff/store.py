"""SQLite persistence for handoff records (REQ-HANDOFF-CREATE-1)."""

from __future__ import annotations

import sqlite3
import uuid
from datetime import UTC, datetime
from pathlib import Path

from handoff.models import Handoff, HandoffCreate

DEFAULT_DB = Path("data/handoffs.db")


def connect(db_path: Path | str = DEFAULT_DB) -> sqlite3.Connection:
    """Open a connection, creating the parent directory when missing.

    ``check_same_thread=False`` is required because FastAPI runs the sync
    ``get_conn`` dependency and the sync endpoint body on different threadpool
    workers. Each connection is request-scoped and closed in ``get_conn``, so it
    is never shared between concurrent requests.
    """
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    """Create the handoff table when absent."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS handoffs (
            id TEXT PRIMARY KEY,
            author_id TEXT NOT NULL,
            created_at TEXT NOT NULL,
            severity TEXT NOT NULL,
            summary TEXT NOT NULL
        )
        """
    )
    conn.commit()


def count_handoffs(conn: sqlite3.Connection) -> int:
    """Return the number of stored rows, used to prove rejections store nothing."""
    row = conn.execute("SELECT COUNT(*) AS n FROM handoffs").fetchone()
    return int(row["n"])


def query_handoffs(
    conn: sqlite3.Connection,
    *,
    limit: int,
    severity: str | None = None,
    since: datetime | None = None,
    until: datetime | None = None,
) -> list[Handoff]:
    """Return stored handoffs newest-first (REQ-HANDOFF-LIST-1)."""
    clauses: list[str] = []
    params: list[object] = []
    if severity is not None:
        clauses.append("severity = ?")
        params.append(severity)
    if since is not None:
        clauses.append("created_at >= ?")
        params.append(since.isoformat())
    if until is not None:
        clauses.append("created_at <= ?")
        params.append(until.isoformat())
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = conn.execute(
        f"""
        SELECT id, author_id, created_at, severity, summary
        FROM handoffs
        {where}
        ORDER BY created_at DESC, id DESC
        LIMIT ?
        """,
        (*params, limit),
    ).fetchall()
    return [
        Handoff(
            id=row["id"],
            author_id=row["author_id"],
            created_at=datetime.fromisoformat(row["created_at"]),
            severity=row["severity"],
            summary=row["summary"],
        )
        for row in rows
    ]


def insert_handoff(conn: sqlite3.Connection, payload: HandoffCreate) -> Handoff:
    """Store one validated payload and return it with a stable id."""
    record = Handoff(
        id=str(uuid.uuid4()),
        author_id=payload.author_id,
        created_at=datetime.now(UTC),
        severity=payload.severity,
        summary=payload.summary,
    )
    conn.execute(
        """
        INSERT INTO handoffs (id, author_id, created_at, severity, summary)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            record.id,
            record.author_id,
            record.created_at.isoformat(),
            record.severity,
            record.summary,
        ),
    )
    conn.commit()
    return record

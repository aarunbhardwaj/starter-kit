"""Tests for AC-HANDOFF-LIST-1, AC-HANDOFF-LIST-2, AC-HANDOFF-LIST-3."""

import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi.testclient import TestClient

from handoff.main import create_app
from handoff.store import connect, init_db


def _seed(db: Path, rows: list[tuple[str, str, datetime, str, str]]) -> None:
    """Insert rows with controlled timestamps so ordering is deterministic."""
    conn = connect(db)
    try:
        init_db(conn)
        conn.executemany(
            "INSERT INTO handoffs (id, author_id, created_at, severity, summary) VALUES (?, ?, ?, ?, ?)",
            [(rid, author, created.isoformat(), sev, summary) for rid, author, created, sev, summary in rows],
        )
        conn.commit()
    finally:
        conn.close()


def _client(db: Path) -> TestClient:
    return TestClient(create_app(db))


def test_ac_handoff_list_1_default_list_is_newest_first_within_limit(tmp_path: Path) -> None:
    """AC-HANDOFF-LIST-1: 200, at most 20 rows, ordered by created_at descending."""
    db = tmp_path / "handoffs.db"
    base = datetime(2026, 12, 21, 10, 0, tzinfo=UTC)
    _seed(
        db,
        [
            ("id-old", "alex", base, "info", "oldest note"),
            ("id-mid", "blair", base + timedelta(hours=1), "warning", "middle note"),
            ("id-new", "casey", base + timedelta(hours=2), "critical", "newest note"),
        ],
    )
    response = _client(db).get("/handoffs")
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 3
    assert len(body) <= 20
    assert [row["id"] for row in body] == ["id-new", "id-mid", "id-old"]
    created = [row["created_at"] for row in body]
    assert created == sorted(created, reverse=True)


def test_ac_handoff_list_2_severity_filter_excludes_other_severities(tmp_path: Path) -> None:
    """AC-HANDOFF-LIST-2: only warning rows returned, info row absent."""
    db = tmp_path / "handoffs.db"
    base = datetime(2026, 12, 21, 10, 0, tzinfo=UTC)
    _seed(
        db,
        [
            ("id-warn", "alex", base, "warning", "disk almost full"),
            ("id-info", "blair", base + timedelta(minutes=1), "info", "routine restart"),
            ("id-crit", "casey", base + timedelta(minutes=2), "critical", "database down"),
        ],
    )
    response = _client(db).get("/handoffs?severity=warning")
    assert response.status_code == 200
    body = response.json()
    assert body
    assert all(row["severity"] == "warning" for row in body)
    returned_ids = {row["id"] for row in body}
    assert "id-warn" in returned_ids
    assert "id-info" not in returned_ids
    assert "id-crit" not in returned_ids


def test_ac_handoff_list_3_invalid_since_returns_400_not_500(tmp_path: Path) -> None:
    """AC-HANDOFF-LIST-3: malformed since returns 400 and is not a 500."""
    db = tmp_path / "handoffs.db"
    _seed(db, [])
    response = _client(db).get("/handoffs?since=not-a-timestamp")
    assert response.status_code == 400
    assert response.status_code != 500

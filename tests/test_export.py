"""Tests for AC-HANDOFF-EXPORT-1 and AC-HANDOFF-EXPORT-2."""

from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi.testclient import TestClient

from handoff.main import create_app
from handoff.store import connect, init_db


def _seed(db: Path, rows: list[tuple[str, str, datetime, str, str]]) -> None:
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


def test_ac_handoff_export_1_window_rows_become_bullet_lines(tmp_path: Path) -> None:
    """AC-HANDOFF-EXPORT-1: 200, text/markdown, one bullet per in-window row."""
    db = tmp_path / "handoffs.db"
    base = datetime(2026, 12, 21, 10, 0, tzinfo=UTC)
    _seed(
        db,
        [
            ("id-a", "alex", base, "warning", "backup job lagging"),
            ("id-b", "blair", base + timedelta(hours=1), "critical", "certificate expires tonight"),
            ("id-out", "casey", base - timedelta(days=3), "info", "outside the window"),
        ],
    )
    since = (base - timedelta(minutes=1)).isoformat()
    until = (base + timedelta(hours=2)).isoformat()
    response = TestClient(create_app(db)).get(
        "/handoffs/briefing", params={"since": since, "until": until}
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/markdown")
    body = response.text
    bullet_lines = [line for line in body.splitlines() if line.startswith("- ")]
    assert len(bullet_lines) == 2
    assert any("backup job lagging" in line for line in bullet_lines)
    assert any("certificate expires tonight" in line for line in bullet_lines)
    assert "outside the window" not in body


def test_ac_handoff_export_2_empty_window_returns_title_and_period_no_bullets(tmp_path: Path) -> None:
    """AC-HANDOFF-EXPORT-2: 200 with title and period, no bullet lines, not an error."""
    db = tmp_path / "handoffs.db"
    base = datetime(2026, 12, 21, 10, 0, tzinfo=UTC)
    _seed(db, [("id-a", "alex", base, "info", "stored elsewhere in time")])
    since = (base + timedelta(days=5)).isoformat()
    until = (base + timedelta(days=6)).isoformat()
    response = TestClient(create_app(db)).get(
        "/handoffs/briefing", params={"since": since, "until": until}
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/markdown")
    body = response.text
    assert "# Shift briefing" in body
    assert "Period:" in body
    bullet_lines = [line for line in body.splitlines() if line.startswith("- ")]
    assert bullet_lines == []

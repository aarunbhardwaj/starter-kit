"""Tests for AC-HANDOFF-CREATE-1, AC-HANDOFF-CREATE-2, AC-HANDOFF-CREATE-3."""

from pathlib import Path

from fastapi.testclient import TestClient

from handoff.main import create_app
from handoff.store import connect, count_handoffs


def _client(tmp_path: Path) -> TestClient:
    return TestClient(create_app(tmp_path / "handoffs.db"))


def test_ac_handoff_create_1_valid_payload_returns_id_and_row_is_readable(tmp_path: Path) -> None:
    """AC-HANDOFF-CREATE-1: 201 with non-empty id, and stored rows contain that id."""
    db = tmp_path / "handoffs.db"
    client = TestClient(create_app(db))
    response = client.post(
        "/handoffs",
        json={"author_id": "alex", "severity": "warning", "summary": "Deploy pending"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    assert body["author_id"] == "alex"
    assert body["severity"] == "warning"
    assert body["summary"] == "Deploy pending"
    assert body["created_at"]

    conn = connect(db)
    try:
        rows = conn.execute(
            "SELECT id FROM handoffs WHERE id = ?", (body["id"],)
        ).fetchall()
        assert count_handoffs(conn) == 1
        assert len(rows) == 1
        assert rows[0]["id"] == body["id"]
    finally:
        conn.close()


def test_ac_handoff_create_2_missing_summary_rejected_without_storing(tmp_path: Path) -> None:
    """AC-HANDOFF-CREATE-2: 400 and row count stays 0."""
    db = tmp_path / "handoffs.db"
    client = TestClient(create_app(db))
    response = client.post("/handoffs", json={"author_id": "alex", "severity": "info"})
    assert response.status_code == 400
    conn = connect(db)
    try:
        assert count_handoffs(conn) == 0
    finally:
        conn.close()


def test_ac_handoff_create_3_invalid_severity_rejected_without_storing(tmp_path: Path) -> None:
    """AC-HANDOFF-CREATE-3: 400 and row count stays 0."""
    db = tmp_path / "handoffs.db"
    client = TestClient(create_app(db))
    response = client.post(
        "/handoffs",
        json={"author_id": "alex", "severity": "urgent", "summary": "Bad severity"},
    )
    assert response.status_code == 400
    conn = connect(db)
    try:
        assert count_handoffs(conn) == 0
    finally:
        conn.close()

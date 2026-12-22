"""Tests for creating handoff entries (specs/handoff-create.md)."""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from handoff.main import create_app


@pytest.fixture()
def client(tmp_path):
    """Return a client bound to a temporary database."""
    app = create_app(db_path=tmp_path / "handoffs.db")
    return TestClient(app)


@pytest.fixture()
def db_path(tmp_path):
    """Return the database path used by the client fixture."""
    return tmp_path / "handoffs.db"


def count_rows(db_path) -> int:
    """Count stored rows directly, bypassing the API."""
    conn = sqlite3.connect(db_path)
    try:
        return int(conn.execute("SELECT COUNT(*) FROM handoffs").fetchone()[0])
    finally:
        conn.close()


def test_ac_handoff_create_1_valid_payload_persists_one_row(client, db_path):
    """AC-HANDOFF-CREATE-1: 201, non-empty id, exactly one matching stored row."""
    response = client.post(
        "/handoffs",
        json={"author_id": "alex", "severity": "warning", "summary": "Deploy pending"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"]

    conn = sqlite3.connect(db_path)
    try:
        rows = conn.execute("SELECT id FROM handoffs").fetchall()
    finally:
        conn.close()
    assert len(rows) == 1
    assert rows[0][0] == body["id"]


def test_ac_handoff_create_2_missing_summary_rejected_without_storing(client, db_path):
    """AC-HANDOFF-CREATE-2: missing summary returns 400 and stores nothing."""
    response = client.post(
        "/handoffs",
        json={"author_id": "alex", "severity": "warning"},
    )

    assert response.status_code == 400
    assert count_rows(db_path) == 0


def test_ac_handoff_create_3_invalid_severity_rejected_without_storing(client, db_path):
    """AC-HANDOFF-CREATE-3: severity 'urgent' returns 400 and stores nothing."""
    response = client.post(
        "/handoffs",
        json={"author_id": "alex", "severity": "urgent", "summary": "Deploy pending"},
    )

    assert response.status_code == 400
    assert count_rows(db_path) == 0

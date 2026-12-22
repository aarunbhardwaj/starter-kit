"""Tests for listing and filtering handoffs (specs/handoff-list.md)."""

import pytest
from fastapi.testclient import TestClient

from handoff.main import create_app


@pytest.fixture()
def client(tmp_path):
    """Return a client bound to a temporary database."""
    app = create_app(db_path=tmp_path / "handoffs.db")
    return TestClient(app)


def store(client, *, author_id, severity, summary):
    """Create one handoff and return the response body."""
    response = client.post(
        "/handoffs",
        json={"author_id": author_id, "severity": severity, "summary": summary},
    )
    assert response.status_code == 201
    return response.json()


def test_ac_handoff_list_1_default_list_is_capped_and_newest_first(client):
    """AC-HANDOFF-LIST-1: 200, at most 20 rows, newest-first."""
    first = store(client, author_id="alex", severity="info", summary="first")
    second = store(client, author_id="alex", severity="warning", summary="second")

    response = client.get("/handoffs")

    assert response.status_code == 200
    rows = response.json()
    assert len(rows) <= 20
    assert [row["id"] for row in rows] == [second["id"], first["id"]]


def test_ac_handoff_list_2_severity_filter_excludes_other_severities(client):
    """AC-HANDOFF-LIST-2: only matching severity returned, others absent."""
    warning = store(client, author_id="alex", severity="warning", summary="needs eyes")
    other = store(client, author_id="sam", severity="info", summary="routine")

    response = client.get("/handoffs", params={"severity": "warning"})

    assert response.status_code == 200
    rows = response.json()
    assert all(row["severity"] == "warning" for row in rows)
    returned = {row["id"] for row in rows}
    assert warning["id"] in returned
    assert other["id"] not in returned


def test_ac_handoff_list_3_malformed_since_returns_400_not_500(client):
    """AC-HANDOFF-LIST-3: malformed since returns 400 with a JSON body."""
    response = client.get("/handoffs", params={"since": "not-a-timestamp"})

    assert response.status_code == 400
    assert response.json()["detail"]

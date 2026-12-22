"""Tests for the markdown shift briefing (specs/handoff-export.md)."""

from datetime import UTC, datetime, timedelta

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


def bullets(body: str) -> list[str]:
    """Return the markdown bullet lines in a briefing body."""
    return [line for line in body.splitlines() if line.startswith("- ")]


def test_ac_handoff_export_1_window_includes_all_handoffs_in_window(client):
    """AC-HANDOFF-EXPORT-1: 200, text/markdown, exactly two bullets with severity and summary."""
    store(client, author_id="alex", severity="warning", summary="Deploy pending")
    store(client, author_id="sam", severity="critical", summary="Disk almost full")

    since = (datetime.now(UTC) - timedelta(hours=1)).isoformat()
    until = (datetime.now(UTC) + timedelta(hours=1)).isoformat()
    response = client.get("/handoffs/briefing", params={"since": since, "until": until})

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/markdown")
    lines = bullets(response.text)
    assert len(lines) == 2
    assert any("warning" in line and "Deploy pending" in line for line in lines)
    assert any("critical" in line and "Disk almost full" in line for line in lines)


def test_ac_handoff_export_2_empty_window_returns_title_and_no_bullets(client):
    """AC-HANDOFF-EXPORT-2: 200, title and period present, zero bullets."""
    since = "2027-01-01T00:00:00Z"
    until = "2027-01-02T00:00:00Z"
    response = client.get("/handoffs/briefing", params={"since": since, "until": until})

    assert response.status_code == 200
    assert "# Shift briefing" in response.text
    assert "Period:" in response.text
    assert bullets(response.text) == []


def test_unencoded_plus_offset_is_accepted(client):
    """A raw +00:00 offset arrives as a space and must still parse.

    Regression test: live curl against the running service sent
    ``since=2026-12-22T00:00:00+00:00`` and got a 400 because query decoding
    turns ``+`` into a space. pytest passed because it percent-encoded the
    value, so this case is asserted at the parser boundary instead.
    """
    from handoff.routes import parse_instant

    parsed = parse_instant("2026-12-22T00:00:00 00:00")

    assert parsed.isoformat() == "2026-12-22T00:00:00+00:00"
    assert parse_instant("2026-12-22T00:00:00+00:00") == parsed
    assert parse_instant("2026-12-22T00:00:00Z") == parsed

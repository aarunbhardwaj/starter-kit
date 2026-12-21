"""Tests for AC-HANDOFF-UI-1 and AC-HANDOFF-UI-2."""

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


def test_ac_handoff_ui_1_page_posts_the_same_fields_and_returns_201(tmp_path: Path) -> None:
    """AC-HANDOFF-UI-1: the page exposes the create form, and its POST returns 201 with the summary listed."""
    db = tmp_path / "handoffs.db"
    client = TestClient(create_app(db))
    page = client.get("/")
    assert page.status_code == 200
    assert page.headers["content-type"].startswith("text/html")
    html = page.text

    # The form submits exactly the create contract fields.
    for control in ('id="author_id"', 'id="severity"', 'id="summary"'):
        assert control in html
    assert "fetch('/handoffs'" in html
    assert "method: 'POST'" in html

    summary = "handoff created from the page"
    response = client.post(
        "/handoffs",
        json={"author_id": "alex", "severity": "warning", "summary": summary},
    )
    assert response.status_code == 201

    # The summary the form would have submitted is now in the page's list region.
    refreshed = client.get("/")
    assert summary in refreshed.text
    assert 'data-testid="handoff-row"' in refreshed.text


def test_ac_handoff_ui_2_page_renders_one_row_per_api_row(tmp_path: Path) -> None:
    """AC-HANDOFF-UI-2: one list row per GET /handoffs row, using the same field values."""
    db = tmp_path / "handoffs.db"
    base = datetime(2026, 12, 21, 10, 0, tzinfo=UTC)
    _seed(
        db,
        [
            ("id-a", "alex", base, "warning", "backup job lagging"),
            ("id-b", "blair", base + timedelta(minutes=5), "critical", "certificate expires tonight"),
            ("id-c", "casey", base + timedelta(minutes=9), "info", "routine restart done"),
        ],
    )
    client = TestClient(create_app(db))
    api_rows = client.get("/handoffs").json()
    html = client.get("/").text

    assert html.count('data-testid="handoff-row"') == len(api_rows) == 3
    for row in api_rows:
        assert row["summary"] in html
        assert row["author_id"] in html
        assert f'data-severity="{row["severity"]}"' in html

"""Health probe used by the DEPLOY.md smoke path."""

from pathlib import Path

from fastapi.testclient import TestClient

from handoff.main import create_app


def test_health_returns_ok(tmp_path: Path) -> None:
    client = TestClient(create_app(tmp_path / "handoffs.db"))
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

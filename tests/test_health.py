"""Health endpoint smoke test used by the DEPLOY.md verification path."""

from fastapi.testclient import TestClient

from handoff.main import create_app


def test_health(tmp_path) -> None:
    client = TestClient(create_app(tmp_path / "handoffs.db"))
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

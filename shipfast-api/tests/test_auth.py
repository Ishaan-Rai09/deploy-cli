from fastapi.testclient import TestClient

from app.main import app


def test_oauth_start() -> None:
    client = TestClient(app)
    response = client.post("/v1/auth/github/start")
    assert response.status_code == 200
    assert "auth_url" in response.json()

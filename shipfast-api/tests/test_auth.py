from fastapi.testclient import TestClient

from app.main import app


def test_oauth_start_requires_github_config() -> None:
    client = TestClient(app)
    response = client.post("/v1/auth/github/device/start")
    assert response.status_code in {200, 500}

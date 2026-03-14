import io

from fastapi.testclient import TestClient

from app.main import app


def test_deployment_requires_auth() -> None:
    client = TestClient(app)
    files = {"archive": ("project.tar.gz", io.BytesIO(b"x"), "application/gzip")}
    data = {"framework": "fastapi", "dependency_file": "requirements.txt"}
    response = client.post("/v1/deployments", files=files, data=data)
    assert response.status_code == 401

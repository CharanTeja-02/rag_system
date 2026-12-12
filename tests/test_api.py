"""API smoke test; skipped until backend dependencies are installed."""
import importlib.util
import pytest


@pytest.mark.skipif(importlib.util.find_spec("fastapi") is None, reason="Install backend requirements for API tests")
def test_health_route_is_registered():
    from backend.app.main import app
    from fastapi.testclient import TestClient
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.skipif(importlib.util.find_spec("fastapi") is None, reason="Install backend requirements for API tests")
def test_api_lists_documents_and_rejects_invalid_upload():
    from backend.app.main import app
    from fastapi.testclient import TestClient
    with TestClient(app) as client:
        assert client.get("/api/documents").json() == []
        response = client.post("/api/documents/upload", files={"file": ("notes.txt", b"hello")})
    assert response.status_code == 400

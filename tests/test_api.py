import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_serves_mobile_web_interface():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "MS CODE AI" in response.text


def test_health():
    response = client.get("/health")
    assert response.json()["status"] == "ok"
    assert response.json()["service"] == "ms-code-ai-api"


def test_api_requires_key():
    assert client.get("/v1/models").status_code == 401


def test_code_workspace_requires_key():
    assert client.get("/v1/code/projects").status_code == 401

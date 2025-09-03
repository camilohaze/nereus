from fastapi.testclient import TestClient
from apps.controller.main import app

def test_controller_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

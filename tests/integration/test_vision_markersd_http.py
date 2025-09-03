from fastapi.testclient import TestClient
from apps.vision_markersd.main import app

def test_vision_markersd_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

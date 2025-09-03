from fastapi.testclient import TestClient
from services.geofence.main import app

def test_geofence_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

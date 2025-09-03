from fastapi.testclient import TestClient
from services.geofence_edit.main import app

def test_geofence_edit_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

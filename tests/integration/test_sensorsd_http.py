from fastapi.testclient import TestClient
from apps.sensorsd.main import app

def test_sensorsd_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

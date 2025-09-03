from fastapi.testclient import TestClient
from services.timeseriesd.main import app

def test_timeseriesd_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

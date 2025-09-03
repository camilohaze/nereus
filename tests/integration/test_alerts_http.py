from fastapi.testclient import TestClient
from services.alerts.main import app

def test_alerts_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

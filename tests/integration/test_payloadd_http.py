from fastapi.testclient import TestClient
from apps.payloadd.main import app

def test_payloadd_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

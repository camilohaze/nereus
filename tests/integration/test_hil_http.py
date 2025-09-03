from fastapi.testclient import TestClient
from services.hil.main import app

def test_hil_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

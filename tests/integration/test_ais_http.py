from fastapi.testclient import TestClient
from services.ais.main import app

def test_ais_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

from fastapi.testclient import TestClient
from services.observability.main import app

def test_observability_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

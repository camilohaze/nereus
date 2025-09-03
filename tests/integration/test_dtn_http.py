from fastapi.testclient import TestClient
from services.dtn.main import app

def test_dtn_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

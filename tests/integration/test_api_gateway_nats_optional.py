from fastapi.testclient import TestClient
from services.api_gateway.main import app

def test_gateway_starts_without_nats_env():
    c = TestClient(app)
    r = c.get("/health")
    assert r.status_code == 200

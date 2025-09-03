from fastapi.testclient import TestClient
from services.api_gateway.main import app as gw_app

def test_gateway_throttle_state():
    client = TestClient(gw_app)
    r = client.post("/throttle", json={"enabled": True, "rate": 42})
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["ok"] is True
    assert data["throttle"]["enabled"] is True
    assert data["throttle"]["rate"] == 42

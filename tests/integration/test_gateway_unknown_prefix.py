from fastapi.testclient import TestClient
from services.api_gateway.main import app as gw_app

def test_gateway_unknown_prefix_404():
    client = TestClient(gw_app)
    r = client.get("/__nope__/ping")
    assert r.status_code == 404
    body = r.json()
    assert "Unknown prefix" in body["detail"]

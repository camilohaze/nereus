from fastapi.testclient import TestClient
from services.api_gateway.main import app

def test_preflight_ok():
    client = TestClient(app)
    body = {
        "payload_kg": 10.0,
        "target_depth_m": 5.0,
        "hatch_closed": True,
        "seals_ok": True,
        "battery_locked": True,
        "panel_watts": 50.0,
        "n_panels": 6,
        "eff": 1.0,
        "load_w": 400.0,
        "batt_wh": 15000.0,
        "soc_now": 80.0
    }
    r = client.post("/preflight", json=body)
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert "projected" in data and "wh_day" in data["projected"] and "soc_24h" in data["projected"]

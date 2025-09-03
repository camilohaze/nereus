from fastapi.testclient import TestClient
from apps.controller.main import app

def test_controller_preflight_ok():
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
    assert "ok" in data
    # read state endpoint
    s = client.get("/state")
    assert s.status_code == 200

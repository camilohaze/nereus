import os
from fastapi.testclient import TestClient
from apps.controller.main import app

def test_alert_action_auth_and_flag(monkeypatch):
    # mock downstream to avoid real calls
    import requests
    class R:
        status_code = 200
        headers = {"content-type":"application/json"}
        def json(self): return {"applied": True}
        def raise_for_status(self): pass
    monkeypatch.setattr(requests, "post", lambda *a, **k: R())

    client = TestClient(app)

    # No header => 401
    os.environ.pop("ALLOW_INSECURE_DEV", None)
    os.environ["ALLOW_ALERT_ACTIONS"] = "1"
    r1 = client.post("/alert_action", json={"action":"nav_hold","params":{}})
    assert r1.status_code == 401

    # Header pero deshabilitado => 403
    os.environ["ALLOW_ALERT_ACTIONS"] = "0"
    r2 = client.post("/alert_action", headers={"X-Internal-Auth":"1"}, json={"action":"nav_hold","params":{}})
    assert r2.status_code == 403

    # Header + habilitado => 200
    os.environ["ALLOW_ALERT_ACTIONS"] = "1"
    r3 = client.post("/alert_action", headers={"X-Internal-Auth":"1"}, json={"action":"nav_hold","params":{}})
    assert r3.status_code == 200

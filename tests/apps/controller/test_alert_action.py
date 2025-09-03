import os
import json
from fastapi.testclient import TestClient
from apps.controller.main import app

def test_alert_action_ok(monkeypatch):
    os.environ["ALLOW_ALERT_ACTIONS"] = "1"
    
    class R:
        status_code = 200
        headers = {"content-type": "application/json"}
        def json(self):
            return {"applied": True}

        def raise_for_status(self): pass

    def fake_post(url, *args, **kwargs):
        return R()

    import requests
    monkeypatch.setattr(requests, "post", fake_post)

    client = TestClient(app)
    resp = client.post("/alert_action",
        headers={"X-Internal-Auth": "1"},
        json={"action": "nav_hold", "params": {}}
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["ok"] is True
    assert data["detail"]["applied"] is True

import os
from fastapi.testclient import TestClient

# This test ensures API Gateway prefix proxy forwards to the correct internal URLs,
# without requiring real downstream services. We monkeypatch requests.request.
def test_gateway_prefix_proxy_forwards(monkeypatch):
    os.environ["ALLOW_ALERT_ACTIONS"] = "1"
    os.environ["CONTROLLER_TOKEN"] = "abc123"

    from services.api_gateway.main import app as gw_app
    import requests

    forwarded = {}

    class FakeResp:
        def __init__(self, url, payload=None, status=200, content_type="application/json"):
            self.status_code = status
            self.headers = {"content-type": content_type}
            import json as _json
            self.content = _json.dumps(payload or {"ok": True, "url": url}).encode("utf-8")
        def json(self):
            import json as _json
            return _json.loads(self.content.decode("utf-8"))

    def fake_request(method, url, **kwargs):
        # record last forwarded URL for each method
        forwarded[method] = url
        return FakeResp(url)

    monkeypatch.setattr(requests, "request", fake_request)

    client = TestClient(gw_app)

    # /controller/alert_action -> http://controller:8000/alert_action
    r1 = client.post("/controller/alert_action",
                     headers={"Authorization": "Bearer abc123"},
                     json={"action":"nav_hold","params":{}})
    assert r1.status_code == 200
    assert forwarded["POST"].startswith("http://controller:8000/alert_action")

    # /ia/predict -> http://ia:8000/predict
    r2 = client.post("/ia/predict", json={"task":"nav_policy","features":{"wave_height":1.5}})
    assert r2.status_code == 200
    assert forwarded["POST"].startswith("http://ia:8000/predict")

    # /navstack/resume -> http://navstack:8000/resume
    r3 = client.post("/navstack/resume")
    assert r3.status_code == 200
    assert forwarded["POST"].startswith("http://navstack:8000/resume")

    # /router_planner/cost_boost -> http://router_planner:8000/cost_boost
    r4 = client.post("/router_planner/cost_boost", json={"factor": 1.1})
    assert r4.status_code == 200
    assert forwarded["POST"].startswith("http://router_planner:8000/cost_boost")

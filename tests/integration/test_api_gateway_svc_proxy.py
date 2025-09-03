from fastapi.testclient import TestClient
from services.api_gateway.main import app
import os

class _Resp:
    def __init__(self, code=200, data=None, text=""):
        self.status_code = code
        self._data = data if data is not None else {"ok": True}
        self.text = text
    def json(self):
        return self._data

def test_svc_proxy_health_ok(monkeypatch):
    # Configure mapping
    monkeypatch.setenv("SVC_HEALTH_URL__CONTROLLER", "http://controller:8000/health")
    # Monkeypatch httpx.get to avoid external calls
    import services.api_gateway.svc_proxy as sp
    def fake_get(url, timeout=2.0):
        assert url == "http://controller:8000/health"
        return _Resp(200, {"ok": True, "state":"IDLE"})
    monkeypatch.setattr(sp.httpx, "get", fake_get)

    c = TestClient(app)
    r = c.get("/svc/controller/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status_code"] == 200
    assert body["payload"]["ok"] is True

def test_svc_proxy_unconfigured():
    c = TestClient(app)
    r = c.get("/svc/unknown/health")
    assert r.status_code == 503

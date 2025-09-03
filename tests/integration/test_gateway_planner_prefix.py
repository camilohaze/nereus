import os, json, time, base64, hmac, hashlib
from fastapi.testclient import TestClient
from services.api_gateway.main import app

def _hs256(secret: str, payload: dict) -> str:
    header = {"alg":"HS256","typ":"JWT"}
    def b64(data):
        return base64.urlsafe_b64encode(json.dumps(data).encode()).rstrip(b"=").decode()
    signing_input = f"{b64(header)}.{b64(payload)}".encode()
    sig = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
    sig_b64 = base64.urlsafe_b64encode(sig).rstrip(b"=").decode()
    return f"{b64(header)}.{b64(payload)}.{sig_b64}"

def _auth_headers():
    secret = os.environ.get("NEREUS_JWT_SECRET", "devsecret_change_in_prod")
    now = int(time.time())
    token = _hs256(secret, {"sub":"it","iat":now, "exp": now+3600})
    return {"Authorization": f"Bearer {token}"}

def test_proxy_router_planner_multi(monkeypatch):
    os.environ["PLANNER_URL"] = "http://router_planner:8000"
    from services.api_gateway import main as gw_main

    forwarded = {}
    def fake_request(method, url, params=None, data=None, headers=None, timeout=None):
        # Validar que reciba la URL esperada
        forwarded["url"] = url
        class R:
            status_code = 200
            headers = {"content-type":"application/json"}
            content = b'{"ok": true, "service": "multi"}'
        return R()
    monkeypatch.setattr("services.api_gateway.main.requests.request", fake_request)

    client = TestClient(app)
    r = client.get("/router_planner/multi", headers=_auth_headers())
    assert r.status_code == 200
    assert forwarded["url"].endswith("/multi")

def test_proxy_router_planner_qgis(monkeypatch):
    os.environ["PLANNER_URL"] = "http://router_planner:8000"

    def fake_request(method, url, params=None, data=None, headers=None, timeout=None):
        class R:
            status_code = 200
            headers = {"content-type":"application/json"}
            content = b'{"ok": true, "service": "qgis"}'
        return R()
    monkeypatch.setattr("services.api_gateway.main.requests.request", fake_request)
    client = TestClient(app)
    r = client.get("/router_planner/qgis", headers=_auth_headers())
    assert r.status_code == 200

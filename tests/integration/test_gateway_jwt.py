import os, json, time, hmac, hashlib, base64
from fastapi.testclient import TestClient
from services.api_gateway.main import app as gw_app

def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode('utf-8').rstrip('=')

def _mk_jwt(secret: str, iss=None, aud=None, sub="tester", scopes=None, exp_s=3600):
    header = {"alg":"HS256","typ":"JWT"}
    now = int(time.time())
    payload = {"sub": sub, "iat": now, "exp": now+exp_s}
    if iss: payload["iss"] = iss
    if aud: payload["aud"] = aud
    if scopes: payload["scopes"] = scopes
    s = _b64url(json.dumps(header).encode()) + "." + _b64url(json.dumps(payload).encode())
    sig = hmac.new(secret.encode(), s.encode(), hashlib.sha256).digest()
    return s + "." + _b64url(sig)

def test_gateway_requires_jwt_for_proxy(monkeypatch):
    os.environ["NEREUS_JWT_SECRET"] = "s3cr3t"
    os.environ["NEREUS_JWT_ISS"] = "nereus"
    os.environ["NEREUS_JWT_AUD"] = "internal"
    client = TestClient(gw_app)

    # missing token -> 401
    r = client.post("/controller/alert_action", json={"action":"nav_hold","params":{}})
    assert r.status_code == 401

    # valid token -> 200; monkeypatch requests.request to capture headers
    import requests
    forwarded = {}
    class FakeResp:
        def __init__(self, url):
            self.status_code = 200
            self.headers = {"content-type":"application/json"}
            self.content = b'{"ok": true}'
        def json(self): import json; return {"ok": True}

    def fake_request(method, url, **kwargs):
        headers = kwargs.get("headers", {})
        forwarded["X-Internal-Auth"] = headers.get("X-Internal-Auth")
        forwarded["X-Subject"] = headers.get("X-Subject")
        forwarded["X-Scopes"] = headers.get("X-Scopes")
        return FakeResp(url)

    monkeypatch.setattr(requests, "request", fake_request)

    token = _mk_jwt("s3cr3t", iss="nereus", aud="internal", sub="svc.test", scopes=["ops","controller"])
    r2 = client.post("/controller/alert_action",
                    headers={"Authorization": f"Bearer {token}"},
                    json={"action":"nav_hold","params":{}})
    assert r2.status_code == 200, r2.text
    assert forwarded["X-Internal-Auth"] == "1"
    assert forwarded["X-Subject"] == "svc.test"
    assert "controller" in (forwarded["X-Scopes"] or "")

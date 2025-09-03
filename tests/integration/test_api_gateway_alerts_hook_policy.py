from fastapi.testclient import TestClient
from services.api_gateway.main import app
import hmac, hashlib, json, os

def _sign(secret: str, body: dict):
    raw = json.dumps(body, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    digest = hmac.new(secret.encode("utf-8"), raw, hashlib.sha256).hexdigest()
    return "sha256="+digest

def test_alerts_hook_storm(monkeypatch):
    client = TestClient(app)
    # Set secret and sign
    secret = "s3cr3t"
    monkeypatch.setenv("ALERTS_HOOK_SECRET", secret)
    body = {"type":"sea_state","swh":3.8,"level":"warning"}
    sig = _sign(secret, body)
    r = client.post("/alerts/hook?dry_run=false", json=body, headers={"X-Hub-Signature-256": sig})
    assert r.status_code == 200
    # Confirm policy
    p = client.get("/routes/policy")
    assert p.status_code == 200
    assert p.json().get("policy") == "storm"

def test_alerts_hook_invalid_signature(monkeypatch):
    client = TestClient(app)
    secret = "s3cr3t"
    monkeypatch.setenv("ALERTS_HOOK_SECRET", secret)
    body = {"type":"energy","soc":10,"level":"critical"}
    # no signature -> 401
    r = client.post("/alerts/hook", json=body)
    assert r.status_code == 401

def test_alerts_hook_energy_sets_emergency(monkeypatch):
    client = TestClient(app)
    secret = "s3cr3t"
    monkeypatch.setenv("ALERTS_HOOK_SECRET", secret)
    body = {"type":"energy","soc":12,"level":"critical"}
    sig = _sign(secret, body)
    r = client.post("/alerts/hook", json=body, headers={"X-Hub-Signature-256": sig})
    assert r.status_code == 200
    pol = client.get("/routes/policy").json()
    assert pol.get("policy") == "emergency"

from fastapi.testclient import TestClient
from services.api_gateway.main import app

def test_routes_policy_roundtrip(tmp_path, monkeypatch):
    client = TestClient(app)
    # GET default
    r = client.get("/routes/policy")
    assert r.status_code == 200
    d = r.json()
    assert d["ok"] and d["policy"] in d["presets"]
    # SET preset
    r2 = client.post("/routes/policy", json={"policy":"eco"})
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["policy"] == "eco"
    # Plan unified without weights should use preset silently
    r3 = client.post("/routes/plan_unified", json={
        "mission_id": "PZ",
        "vessel_id": "NEREUS",
        "start": [-74.1, 4.6],
        "goal": [-74.2, 4.7],
        "alternatives": []
    })
    assert r3.status_code == 200
    assert "alternatives" in r3.json()

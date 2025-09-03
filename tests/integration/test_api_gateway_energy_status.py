from fastapi.testclient import TestClient
from services.api_gateway.main import app

def test_energy_strategy_roundtrip(tmp_path, monkeypatch):
    client = TestClient(app)
    # GET default
    r = client.get("/energy/strategy")
    assert r.status_code == 200
    # POST set
    r2 = client.post("/energy/strategy", json={"strategy":"auto"})
    assert r2.status_code == 200
    assert r2.json()["strategy"] == "auto"

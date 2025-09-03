from fastapi.testclient import TestClient
from services.api_gateway.main import app

def test_energy_forecast_real():
    client = TestClient(app)
    r = client.post("/energy/forecast_real", json={"panel_watts":50.0,"n_panels":6,"eff":1.0,"load_w":400.0,"batt_wh":15000.0,"soc_now":70.0})
    assert r.status_code == 200
    data = r.json()
    assert "wh_day" in data and "soc_24h" in data
    assert data["wh_day"] > 0
    assert 0.0 <= data["soc_24h"] <= 100.0

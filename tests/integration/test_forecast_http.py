from fastapi.testclient import TestClient
from services.forecast.main import app

def test_forecast_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

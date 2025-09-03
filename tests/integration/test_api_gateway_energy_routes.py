from fastapi.testclient import TestClient
from services.api_gateway.main import app

def test_energy_routes_timeseries_unavailable():
    client = TestClient(app)
    r = client.get("/api/energy/timeseries?window=24h")
    # energyd may not be up; assert 503 or 200 JSON
    assert r.status_code in (200, 503)

from fastapi.testclient import TestClient
from services.api_gateway.main import app

def test_routes_plan_unified():
    client = TestClient(app)
    body = {
        "mission_id": "MX",
        "vessel_id": "NEREUS",
        "start": [-74.1, 4.6],
        "goal": [-74.2, 4.7],
        "alternatives": [],
        "candidates": [
            {"distance_nm": 10.0, "risk_score": 0.22, "energy_cost": 5.0},
            {"distance_nm": 9.7, "risk_score": 0.30, "energy_cost": 4.5},
        ]
    }
    r = client.post("/routes/plan_unified", json=body)
    assert r.status_code == 200
    data = r.json()
    assert "alternatives" in data and len(data["alternatives"]) >= 2

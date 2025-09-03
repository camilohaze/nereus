from fastapi.testclient import TestClient
from services.api_gateway.main import app

def test_routes_plan_unified_with_weights():
    client = TestClient(app)
    body = {
        "mission_id": "W1",
        "vessel_id": "NEREUS",
        "start": [-74.1, 4.6],
        "goal": [-74.2, 4.7],
        "alternatives": [],
        "candidates": [
            {"distance_nm": 12.0, "risk_score": 0.25, "energy_cost": 10.0},
            {"distance_nm": 8.0, "risk_score": 0.30, "energy_cost": 6.0}
        ],
        "weights": {"risk": 0.2, "energy": 0.7, "distance": 0.1},
        "swh": 0.0
    }
    r = client.post("/routes/plan_unified", json=body)
    assert r.status_code == 200
    data = r.json()
    names = [a["name"] for a in data.get("alternatives", [])]
    # Con peso alto a energía, debería aparecer al menos un 'pareto_' en el top
    assert any(n.startswith("pareto_") for n in names)

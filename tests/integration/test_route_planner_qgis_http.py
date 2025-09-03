from fastapi.testclient import TestClient
from services.route_planner_qgis.main import app

def test_route_planner_qgis_plan():
    client = TestClient(app)
    body = {
        "mission_id": "M123",
        "vessel_id": "NEREUS",
        "start": [-74.1, 4.6],
        "goal": [-74.2, 4.7],
        "alternatives": [  # seed; API returns recomputed list
            {"name":"seed","distance_nm":1.0,"eta_hours":0.1,"risk_score":0.9,"path_geojson":{"type":"LineString","coordinates":[[-74.1,4.6],[-74.2,4.7]]}}
        ]
    }
    r = client.post("/routes/plan", json=body)
    assert r.status_code == 200
    data = r.json()
    assert "alternatives" in data and len(data["alternatives"]) >= 3

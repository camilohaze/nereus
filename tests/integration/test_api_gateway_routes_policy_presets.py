from fastapi.testclient import TestClient
from services.api_gateway.main import app

def test_preset_storm_limits():
    c = TestClient(app)
    # set preset
    r = c.post("/routes/policy", json={"policy":"storm"})
    assert r.status_code == 200
    # swh below limit → have alternatives (and no 'backup' which has risk 0.35)
    body = {"mission_id":"S1","vessel_id":"N","start":[-74.1,4.6],"goal":[-74.2,4.7],"alternatives":[], "swh": 2.0}
    p = c.post("/routes/plan_unified", json=body)
    assert p.status_code == 200
    alts = p.json().get("alternatives", [])
    assert len(alts) > 0
    names = [a["name"] for a in alts]
    assert "backup" not in names  # risk 0.35 filtrada por risk_max 0.30

def test_preset_storm_swh_block():
    c = TestClient(app)
    c.post("/routes/policy", json={"policy":"storm"})
    body = {"mission_id":"S2","vessel_id":"N","start":[-74.1,4.6],"goal":[-74.2,4.7],"alternatives":[], "swh": 4.0}
    p = c.post("/routes/plan_unified", json=body)
    assert p.status_code == 200
    assert len(p.json().get("alternatives", [])) == 0  # swh > 3.5 → bloqueado

def test_preset_emergency_riskmax():
    c = TestClient(app)
    c.post("/routes/policy", json={"policy":"emergency"})
    body = {"mission_id":"E1","vessel_id":"N","start":[-74.1,4.6],"goal":[-74.2,4.7],"alternatives":[],
            "candidates":[{"distance_nm":10.0,"risk_score":0.40,"energy_cost":5.0},
                          {"distance_nm":9.8,"risk_score":0.32,"energy_cost":5.2}]}
    p = c.post("/routes/plan_unified", json=body)
    assert p.status_code == 200
    names = [a["name"] for a in p.json().get("alternatives", [])]
    # Pareto con risk 0.40 debe ser filtrado; 0.32 permitido
    assert any(n.startswith("pareto_") for n in names)

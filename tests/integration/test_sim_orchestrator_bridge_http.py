from fastapi.testclient import TestClient
from services.sim_orchestrator_bridge.main import app

def test_sim_orchestrator_bridge_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

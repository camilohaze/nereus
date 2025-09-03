from fastapi.testclient import TestClient
from services.sim_orchestrator_ros2.main import app

def test_sim_orchestrator_ros2_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

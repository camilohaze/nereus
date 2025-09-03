from fastapi.testclient import TestClient
from services.route_planner_multi.main import app

def test_route_planner_multi_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

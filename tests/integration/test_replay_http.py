from fastapi.testclient import TestClient
from services.replay.main import app

def test_replay_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

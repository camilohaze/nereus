from fastapi.testclient import TestClient
from services.ml_inference.main import app

def test_ml_inference_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

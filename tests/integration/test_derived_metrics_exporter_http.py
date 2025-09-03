from fastapi.testclient import TestClient
from services.derived_metrics_exporter.main import app

def test_derived_metrics_exporter_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

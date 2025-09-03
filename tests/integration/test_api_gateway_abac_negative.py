from fastapi.testclient import TestClient
from services.api_gateway.main import app

def test_abac_forbidden_path():
    client = TestClient(app)
    # Ruta no permitida por operator
    r = client.get("/secrets/hidden")
    assert r.status_code == 403

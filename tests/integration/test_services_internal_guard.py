from fastapi.testclient import TestClient
import types

def test_service_requires_internal_header_ia(monkeypatch):
    # monkeypatch model loader to avoid heavy deps
    from libs.ml import adaptive_selector
    class DummyModel:
        def predict(self, X): return [1]
        def predict_proba(self, X): return [[0.4, 0.6]]
    def dummy_loader(params, task="nav_policy"):
        return DummyModel(), "default"
    monkeypatch.setattr(adaptive_selector, "load_model_for_env", dummy_loader)

    from services.ia.main import app as ia_app
    client = TestClient(ia_app)
    # sin header -> 401
    r1 = client.post("/predict", json={"task":"nav_policy","features":{"a":1}})
    assert r1.status_code == 401
    # con header -> 200
    r2 = client.post("/predict", headers={"X-Internal-Auth":"1"}, json={"task":"nav_policy","features":{"a":1}})
    assert r2.status_code == 200

def test_app_requires_internal_header_navstack():
    from apps.navstack.main import app as nav_app
    client = TestClient(nav_app)
    r1 = client.post("/hold")
    assert r1.status_code == 401
    r2 = client.post("/hold", headers={"X-Internal-Auth":"1"})
    assert r2.status_code == 200

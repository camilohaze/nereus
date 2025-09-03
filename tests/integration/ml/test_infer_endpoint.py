import json
from fastapi.testclient import TestClient
from services.ml_inference.main import app
from libs.ml.registry import register_model, promote
def test_infer_flow(tmp_path, monkeypatch):
    # prepare model
    import libs.ml.registry as r
    monkeypatch.setattr(r, "MODELS_DIR", tmp_path/"models")
    monkeypatch.setattr(r, "REGISTRY", tmp_path/"models"/"registry.json")
    p = tmp_path/"models"/"nereus_reg"/"1.0.0"/"model.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('{"intercept":1.0, "coef":[0.5,0.5]}', encoding="utf-8")
    register_model("nereus_reg","1.0.0", str(p), {"type":"object"},{"type":"object"})
    promote("nereus_reg","1.0.0")
    # call endpoint
    c = TestClient(app)
    r = c.post("/infer", json={"features":[2,2]})
    assert r.status_code==200
    js = r.json()
    assert "prediction" in js

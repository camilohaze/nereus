
from fastapi.testclient import TestClient
from services.ml_inference.main import app
from libs.ml.registry import register_model, promote

def test_explain_interval(tmp_path, monkeypatch):
    import libs.ml.registry as r
    monkeypatch.setattr(r, "MODELS_DIR", tmp_path/"models")
    monkeypatch.setattr(r, "REGISTRY", tmp_path/"models"/"registry.json")
    p = tmp_path/"models"/"nereus_reg"/"1.0.0"/"model.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('{"intercept":1.0,"coef":[0.5,0.5]}', encoding="utf-8")
    register_model("nereus_reg","1.0.0", str(p), {}, {})
    promote("nereus_reg","1.0.0")
    c = TestClient(app)
    r1 = c.post("/infer_explain", json={"features":[2,2]})
    assert r1.status_code==200 and "explanation" in r1.json()
    r2 = c.post("/infer_interval", json={"features":[2,2]})
    js = r2.json(); assert r2.status_code==200 and "interval" in js

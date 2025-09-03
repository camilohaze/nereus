
from libs.ml.registry import register_model, promote, set_canary, route_model_for_infer, clear_canary
def test_canary_routing(tmp_path, monkeypatch):
    import libs.ml.registry as r
    monkeypatch.setattr(r, "MODELS_DIR", tmp_path/"models")
    monkeypatch.setattr(r, "REGISTRY", tmp_path/"models"/"registry.json")
    p1 = tmp_path/"models"/"m1"/"1"/"model.json"; p1.parent.mkdir(parents=True, exist_ok=True); p1.write_text('{"intercept":0,"coef":[1]}', encoding="utf-8")
    p2 = tmp_path/"models"/"m1"/"2"/"model.json"; p2.parent.mkdir(parents=True, exist_ok=True); p2.write_text('{"intercept":0,"coef":[2]}', encoding="utf-8")
    register_model("m1","1", str(p1), {}, {}); promote("m1","1")
    register_model("m1","2", str(p2), {}, {}); set_canary("m1","2", 0.7)
    # sample routing
    hits_canary = sum(1 for _ in range(200) if route_model_for_infer()["version"]=="2")
    assert hits_canary > 100
    clear_canary()

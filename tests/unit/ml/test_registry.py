from libs.ml.registry import register_model, list_models, promote, active
def test_registry_roundtrip(tmp_path, monkeypatch):
    import libs.ml.registry as r
    monkeypatch.setattr(r, "MODELS_DIR", tmp_path/"models")
    monkeypatch.setattr(r, "REGISTRY", tmp_path/"models"/"registry.json")
    (tmp_path/"models").mkdir(parents=True, exist_ok=True)
    mp = tmp_path/"models"/"nereus_reg"/"1.0.0"/"model.json"
    mp.parent.mkdir(parents=True, exist_ok=True)
    mp.write_text('{"intercept":0, "coef":[1,2]}', encoding="utf-8")
    m = register_model("nereus_reg","1.0.0", str(mp), {"type":"object"},{"type":"object"})
    assert m["model_id"]=="nereus_reg"
    promote("nereus_reg","1.0.0")
    a = active()
    assert a and a["model_id"]=="nereus_reg"

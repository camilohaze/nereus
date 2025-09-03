
def test_ml_experiments_train(tmp_path, monkeypatch):
    # Redirect registry paths to tmp
    import libs.ml.registry as r
    monkeypatch.setattr(r, "MODELS_DIR", tmp_path/"models")
    monkeypatch.setattr(r, "REGISTRY", tmp_path/"models"/"registry.json")
    from libs.ml.experiments.train_experiment import run_experiment
    res = run_experiment(model_id="exp_test", version="0.0.1")
    assert "model" in res and "mae" in res

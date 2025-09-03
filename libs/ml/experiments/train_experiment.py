from __future__ import annotations

"""Experimental training that registers model into the ML registry."""
from pathlib import Path
import json, time
import numpy as np
from libs.ml.registry import register_model, promote
from libs.ml.eval.evaluate import evaluate

def run_experiment(model_id: str="nereus_reg", version: str="1.0.1"):
    # toy data
    X = [[i, i*0.5] for i in range(120)]
    y = [i*1.2 + 0.5*(i*0.5) + 3 for i in range(120)]
    # train
    X1 = np.c_[np.ones(len(X)), np.asarray(X)]
    beta, *_ = np.linalg.lstsq(X1, np.asarray(y), rcond=None)
    b0 = float(beta[0]); coef = beta[1:].astype(float).tolist()
    # save
    outdir = Path(f"data/models/{model_id}/{version}")
    outdir.mkdir(parents=True, exist_ok=True)
    model_path = outdir/"model.json"
    model_path.write_text(json.dumps({"intercept": b0, "coef": coef}, indent=2), encoding="utf-8")
    # metrics
    preds = (b0 + np.asarray(X).dot(np.asarray(coef))).tolist()
    import numpy as np
    mae = float(np.mean(np.abs(np.asarray(preds) - np.asarray(y))))
    (outdir/"metrics.json").write_text(json.dumps({"mae": mae}, indent=2), encoding="utf-8")
    # ref stats for drift
    (outdir/"ref_stats.json").write_text(json.dumps({"y_ref": y[:100]}, indent=2), encoding="utf-8")
    # register + promote
    schema_in = {"type":"object","properties":{"features":{"type":"array","items":{"type":"number"}}}}
    schema_out = {"type":"object","properties":{"prediction":{"type":"number"}}}
    register_model(model_id, version, str(model_path), schema_in, schema_out, extras={"mae": mae})
    promote(model_id, version)
    # eval
    ev = evaluate(str(model_path), X, y)
    return {"model": f"{model_id}:{version}", "mae": ev["mae"], "path": str(model_path)}

if __name__ == "__main__":
    res = run_experiment()
    print(res)

from __future__ import annotations

from pathlib import Path
import json, numpy as np

class LinearReg:
    def __init__(self):
        self.coef_ = None; self.intercept_ = 0.0
    def fit(self, X, y):
        X1 = np.c_[np.ones(len(X)), np.asarray(X)]
        beta, *_ = np.linalg.lstsq(X1, np.asarray(y), rcond=None)
        self.intercept_ = float(beta[0]); self.coef_ = beta[1:].astype(float).tolist(); return self
    def predict(self, X):
        X = np.asarray(X); return (self.intercept_ + X.dot(np.asarray(self.coef_))).tolist()

def train_and_save(model_id: str, version: str, X, y):
    m = LinearReg().fit(X, y)
    outdir = Path(f"data/models/{model_id}/{version}"); outdir.mkdir(parents=True, exist_ok=True)
    (outdir/'model.json').write_text(json.dumps({"intercept": m.intercept_, "coef": m.coef_}, indent=2), encoding="utf-8")
    preds = np.asarray(m.predict(X)); mae = float(np.mean(np.abs(preds - np.asarray(y))))
    (outdir/'metrics.json').write_text(json.dumps({"mae": mae}, indent=2), encoding="utf-8")
    (outdir/'ref_stats.json').write_text(json.dumps({"y_ref": y[:100]}, indent=2), encoding="utf-8")
    return str(outdir/'model.json')

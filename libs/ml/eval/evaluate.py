from __future__ import annotations

from pathlib import Path
import json, numpy as np

def load_model(path: str):
    js = json.loads(Path(path).read_text(encoding="utf-8"))
    return js["intercept"], js["coef"]

def evaluate(model_path: str, X, y):
    b0, coef = load_model(model_path)
    coef = np.asarray(coef); preds = (b0 + np.asarray(X).dot(coef)).tolist()
    mae = float(np.mean(np.abs(np.asarray(preds) - np.asarray(y))))
    return {"mae": mae}

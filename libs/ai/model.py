from __future__ import annotations

from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass
import joblib
import numpy as np

from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, r2_score

@dataclass
class ModelSpec:
    name: str
    task: str  # "classification" | "regression"
    params: Dict[str, Any]

def _make_model(task: str, params: Dict[str, Any]):
    if task == "classification":
        return RandomForestClassifier(**params)
    elif task == "regression":
        return RandomForestRegressor(**params)
    raise ValueError("invalid task")

def train_model(spec: ModelSpec, X, y) -> Tuple[object, Dict[str, float]]:
    mdl = _make_model(spec.task, spec.params or {})
    mdl.fit(X, y)
    metrics: Dict[str, float] = {}
    if spec.task == "classification":
        y_pred = mdl.predict(X)
        metrics["acc"] = float(accuracy_score(y, y_pred))
        metrics["f1"] = float(f1_score(y, y_pred, average="macro"))
    else:
        y_pred = mdl.predict(X)
        metrics["mae"] = float(mean_absolute_error(y, y_pred))
        metrics["r2"] = float(r2_score(y, y_pred))
    return mdl, metrics

def predict_batch(model, X):
    # devuelve dict con predictions y (si clasificación) probas
    out: Dict[str, Any] = {}
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(X)
        out["proba"] = proba.tolist()
    pred = model.predict(X)
    out["pred"] = pred.tolist()
    return out

def load_model(path: str):
    return joblib.load(path)

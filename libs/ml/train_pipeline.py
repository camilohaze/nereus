import numpy as np
from typing import Dict, Tuple
from dataclasses import dataclass
from sklearn.linear_model import Ridge, LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from libs.ml.feature_store import FeatureStore, QuerySpec
from libs.ml.registry import save_model

@dataclass
class TrainResult:
    task: str
    version: str
    mae: float
    r2: float
    rows: int
    meta: Dict

def _split(X: np.ndarray, y: np.ndarray, ratio: float = 0.8) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    n = len(X); k = max(1, int(n*ratio))
    return X[:k], X[k:], y[:k], y[k:]

def train_energy(task: str, qs: QuerySpec, alpha: float = 1.0) -> TrainResult:
    fs = FeatureStore()
    X, y, meta = fs.fetch(qs)
    Xtr, Xte, ytr, yte = _split(X, y)
    est = Ridge(alpha=alpha).fit(Xtr, ytr)
    yhat = est.predict(Xte)
    mae = float(mean_absolute_error(yte, yhat))
    r2 = float(r2_score(yte, yhat))
    meta.update({"task": task, "algo": "Ridge", "mae": mae, "r2": r2, "rows": len(X)})
    out = save_model(task, est, meta)
    return TrainResult(task=task, version=out["version"], mae=mae, r2=r2, rows=len(X), meta=meta)

def train_eta(task: str, qs: QuerySpec) -> TrainResult:
    fs = FeatureStore()
    X, y, meta = fs.fetch(qs)
    Xtr, Xte, ytr, yte = _split(X, y)
    est = LinearRegression().fit(Xtr, ytr)
    yhat = est.predict(Xte)
    mae = float(mean_absolute_error(yte, yhat))
    r2 = float(r2_score(yte, yhat))
    meta.update({"task": task, "algo": "LinearRegression", "mae": mae, "r2": r2, "rows": len(X)})
    out = save_model(task, est, meta)
    return TrainResult(task=task, version=out["version"], mae=mae, r2=r2, rows=len(X), meta=meta)

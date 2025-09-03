from libs.runtime.service_entry import run as _svc_run
from services.observability.selfcheck import snapshot as _self_snapshot
import os, time
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
import numpy as np
from libs.ml.registry import load_model
from libs.security import ratelimiter
from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('services.ais')


APP_NAME = "ais"
MODEL_TASK = os.getenv("AIS_MODEL_TASK", "energy_forecast")
MODEL_VERSION = os.getenv("AIS_MODEL_VERSION")  # may be None -> LATEST
AI_ENABLE_ACTIONS = os.getenv("AI_ENABLE_ACTIONS","false").lower() in ("1","true","yes","on")

app = FastAPI(title="Nereus AIS", version="1.0.0")

class PredictIn(BaseModel):
    x: list[float] = Field(..., description="feature vector")
    task: str | None = None
    version: str | None = None

class PredictOut(BaseModel):
    yhat: float
    task: str
    version: str
    latency_ms: int

@app.get("/health")
def health(*args, **kwargs):
    """Health unificado: delega a selfcheck.snapshot()"""
    try:
        return _self_snapshot()
    except Exception:
        return {"ok": False, "reason": "selfcheck_error"}

def metrics():
    # simple counter replaced by logs; full Prom integration can be added with a collector lib if needed
    return {"up": 1}

@app.post("/predict", response_model=PredictOut)
def predict(p: PredictIn, request: Request):
    key = f"rl:{request.client.host}:ais:predict"
    if not ratelimiter.allow(key, spec=os.getenv("AI_RATE_LIMIT","60/min")):
        raise HTTPException(status_code=429, detail="rate limit")
    task = p.task or MODEL_TASK
    version = p.version or MODEL_VERSION
    t0 = time.time()
    est, meta = load_model(task, version)
    x = np.asarray([p.x], dtype=float)
    y = float(est.predict(x)[0])
    dt = int((time.time() - t0)*1000)
    return PredictOut(yhat=y, task=task, version=meta.get("version", "LATEST"), latency_ms=dt)


from libs.ml.explainability.shap_utils import explain as shap_explain

class PredictExplainOut(PredictOut):
    shap_values: list[float] | None = None
    base_value: float | None = None

@app.post("/predict_explain", response_model=PredictExplainOut)
def predict_explain(p: PredictIn, request: Request):
    key = f"rl:{request.client.host}:ais:predict_explain"
    if not ratelimiter.allow(key, spec=os.getenv("AI_RATE_LIMIT_EXPLAIN","30/min")):
        raise HTTPException(status_code=429, detail="rate limit")
    task = p.task or MODEL_TASK
    version = p.version or MODEL_VERSION
    est, meta = load_model(task, version)
    x = np.asarray([p.x], dtype=float)
    y = float(est.predict(x)[0])
    expl = shap_explain(est, x)
    return PredictExplainOut(yhat=y, task=task, version=meta.get("version","LATEST"),
                             latency_ms=0, shap_values=expl["values"], base_value=expl["base_value"])
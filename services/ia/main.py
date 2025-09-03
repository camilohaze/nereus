from libs.runtime.service_entry import run as _svc_run
from libs.observability.bootstrap import init as _nereus_obs_init
_nereus_obs_init('services.ia')

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Union
import time

from libs.ml.adaptive_selector import load_model_for_env
from libs.ml.explain import get_feature_importance, trace_decision
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])


app = FastAPI(title="Nereus IA Service")

class PredictInput(BaseModel):
    task: str = Field(default="nav_policy")
    # Acepta dict (recomendado) o lista (compatibilidad)
    features: Optional[Union[Dict[str, float], List[float]]] = None

@app.get("/explain")
def explain(task: str = "nav_policy"):
    # Intentar cargar modelo por defecto (sin params) y explicar
    try:
        model, _ = load_model_for_env({}, task=task)
        return {"task": task, "feature_importance": get_feature_importance(model)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/predict")
def predict(payload: PredictInput):
    t0 = time.time()
    try:
        input_payload = payload.features or {}
        model, env = load_model_for_env(input_payload if isinstance(input_payload, dict) else {}, task=payload.task)
        # ejecutar trazado que incluye pred y probas si aplica
        result = trace_decision(input_payload if input_payload is not None else {}, model)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        dt = time.time() - t0
        result.update({"task": payload.task, "env": env, "latency_ms": round(dt * 1000, 2)})
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/trace")
def trace(payload: PredictInput):
    # Sin diferencias funcionales con /predict; aquí se retorna siempre todo el contexto
    return predict(payload)

# ROS opcional (no hace nada si USE_ROS != 1 o ROS no está)
try:
    from .ros_handler import run_ros_node
except Exception:
    def run_ros_node(*args, **kwargs):
        return

try:
    from libs.ml.adaptive_selector import load_model_for_env as _ia_model_loader
except Exception:
    _ia_model_loader = None

@app.on_event("startup")
def _ros_boot():
    if _ia_model_loader is not None:
        run_ros_node(_ia_model_loader)


from pydantic import BaseModel
from typing import Optional

_SPD = {"mode": "auto", "max_knots": None}

class SpeedPolicyIn(BaseModel):
    mode: str = "auto"     # auto|eco|sport
    max_knots: Optional[float] = None

@app.post("/speed_policy")
def set_speed_policy(payload: SpeedPolicyIn):
    _SPD["mode"] = payload.mode
    _SPD["max_knots"] = payload.max_knots
    return {"ok": True, "speed_policy": _SPD}
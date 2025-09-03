from libs.runtime.service_entry import run as _svc_run
from fastapi import FastAPI
app = FastAPI(title='Router Planner')

from libs.observability.bootstrap import init as _nereus_obs_init
_nereus_obs_init('services.router_planner')

# Auto-generated entrypoint
def main():
    print('Starting module:', __name__)

if __name__ == "__main__":
    _svc_run(_svc_run)
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from threading import Lock
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])


_PL_LOCK = Lock()
_PL_CFG = {"window_sec": 0, "cost_boost": 1.0}

class WaitWindowIn(BaseModel):
    seconds: int = 0

@app.post("/wait_window")
def wait_window(payload: WaitWindowIn):
    with _PL_LOCK:
        _PL_CFG["window_sec"] = max(0, int(payload.seconds))
    return {"ok": True, "planner": _PL_CFG}

class CostBoostIn(BaseModel):
    factor: float = 1.0

@app.post("/cost_boost")
def cost_boost(payload: CostBoostIn):
    with _PL_LOCK:
        _PL_CFG["cost_boost"] = float(payload.factor)
    return {"ok": True, "planner": _PL_CFG}
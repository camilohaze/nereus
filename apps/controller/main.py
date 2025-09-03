from libs.runtime.service_entry import run as _svc_run
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import os, requests

# Observabilidad
try:
    from libs.observability.bootstrap import init as _nereus_obs_init
    _nereus_obs_init('apps.controller')
except Exception:
    pass

app = FastAPI(title="Controller")

# Config
ALERT_ACTION_TIMEOUT = float(os.getenv("ALERT_ACTION_TIMEOUT", "3.0"))
URLS = {
    "energyd": os.getenv("ENERGYD_URL", "http://energyd:8000"),
    "navd":    os.getenv("NAVD_URL", "http://navstack:8000"),
    "commsd":  os.getenv("COMMSD_URL", "http://commsd:8000"),
    "planner": os.getenv("PLANNER_URL", "http://router_planner:8000"),
    "api":     os.getenv("API_URL", "http://api_gateway:8000"),
    "ia":      os.getenv("IA_URL", "http://ia:8000"),
    "dtn":     os.getenv("DTN_URL", "http://dtn:8000"),
}

class AlertActionIn(BaseModel):
    action: str
    params: Dict[str, Any] = Field(default_factory=dict)

class AlertActionOut(BaseModel):
    ok: bool
    detail: Optional[Dict[str, Any]] = None

def _require_auth(x_internal: Optional[str]):
    allow_dev = os.getenv('ALLOW_INSECURE_DEV', '0') == '1'
    if not allow_dev and x_internal != '1':
        raise HTTPException(status_code=401, detail='gateway auth required')
    if not allow_dev and os.getenv('ALLOW_ALERT_ACTIONS', '0') != '1':
        raise HTTPException(status_code=403, detail='alert actions disabled')
    return

@app.post("/alert_action", response_model=AlertActionOut)
def alert_action(payload: AlertActionIn, x_internal: Optional[str] = Header(default=None, alias="X-Internal-Auth")):
    _require_auth(x_internal)
    a, p = payload.action, (payload.params or {})
    try:
        if a == "nav_hold":
            r = requests.post(f"{URLS['navd']}/hold", timeout=ALERT_ACTION_TIMEOUT)
        elif a == "nav_resume":
            r = requests.post(f"{URLS['navd']}/resume", timeout=ALERT_ACTION_TIMEOUT)
        elif a == "planner_wait_window":
            r = requests.post(f"{URLS['planner']}/wait_window", json=p, timeout=ALERT_ACTION_TIMEOUT)
        elif a == "ws_restart_energy":
            r = requests.post(f"{URLS['energyd']}/ws/restart", timeout=ALERT_ACTION_TIMEOUT)
        elif a == "api_throttle":
            r = requests.post(f"{URLS['api']}/throttle", json=p, timeout=ALERT_ACTION_TIMEOUT)
        elif a == "schedule_iv_sweep":
            r = requests.post(f"{URLS['energyd']}/iv/schedule", json=p, timeout=ALERT_ACTION_TIMEOUT)
        elif a == "planner_cost_boost":
            r = requests.post(f"{URLS['planner']}/cost_boost", json=p, timeout=ALERT_ACTION_TIMEOUT)
        elif a == "local_replan":
            secs = int(p.get("seconds", 0))
            r = requests.post(f"{URLS['planner']}/wait_window", json={"seconds": secs}, timeout=ALERT_ACTION_TIMEOUT)
        elif a == "evasive_maneuver":
            r = requests.post(f"{URLS['navd']}/hold", timeout=ALERT_ACTION_TIMEOUT)
        elif a == "adjust_speed_policy":
            r = requests.post(f"{URLS['ia']}/speed_policy", json=p, timeout=ALERT_ACTION_TIMEOUT)
        elif a == "dtn_ultra":
            r = requests.post(f"{URLS['dtn']}/ultra", json=p, timeout=ALERT_ACTION_TIMEOUT)
        elif a == "set_energy_save":
            r = requests.post(f"{URLS['energyd']}/energy/what_if", json=p, timeout=ALERT_ACTION_TIMEOUT)
        else:
            raise HTTPException(status_code=400, detail=f"unknown action: {a}")

        r.raise_for_status()
        detail = r.json() if r.headers.get("content-type","").startswith("application/json") else {"status": r.status_code}
        return {"ok": True, "detail": detail}
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"target error: {e}")
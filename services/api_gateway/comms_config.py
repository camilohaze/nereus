
from fastapi import APIRouter, Body, HTTPException
import yaml, pathlib, json, time, requests

router = APIRouter(prefix="/comms", tags=["comms"])
CFG = pathlib.Path("data/configs/comms.yaml")
RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)

@router.get("/config")
def get_cfg():
    if not CFG.exists():
        return {"surfacing":{"moving_interval_min":12,"loiter_interval_min":25,"dwell_seconds":120,"blackout_max_min":60,"heartbeat_min":7,"gps_fix_timeout_s":90,"backoff_min":[5,10,20],"boost_on_poor_coverage":True,"boost_delta_min":-5,"noon_window_sync":True}}
    return yaml.safe_load(CFG.read_text(encoding="utf-8"))

@router.post("/config")
def set_cfg(body: dict = Body(...)):
    if not isinstance(body, dict): raise HTTPException(400, "json inválido")
    CFG.parent.mkdir(parents=True, exist_ok=True)
    CFG.write_text(yaml.safe_dump(body, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return {"ok": True}

@router.post("/surface_now")
def surface_now(body: dict = Body(None)):
    # Proxy a loiter con duración = dwell_seconds
    cfg = get_cfg()
    dwell = int(cfg.get("surfacing",{}).get("dwell_seconds",120))
    try:
        # llamar al propio gateway
        requests.post("http://api_gateway:8000/nav/loiter", json={"radius_m": 12.0, "duration_s": dwell}, timeout=2)
    except Exception:
        pass
    # persistir intención
    (RUNTIME/"surface_now.json").write_text(json.dumps({"ts": time.time(), "duration_s": dwell}, indent=2), encoding="utf-8")
    return {"ok": True, "duration_s": dwell}


from fastapi import APIRouter, Body, HTTPException
import os, time, json, pathlib, threading, requests

router = APIRouter(prefix="/nav", tags=["nav-control"])
RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
AUTO_P = RUNTIME/"autopilot_cmd.json"
AUTOPILOT_URL = os.environ.get("AUTOPILOT_URL","").strip()

def _apply(speed_kn: float=None, yaw_rate_dps: float=None, heading_deg: float=None, mode: str=None):
    payload = {}
    if speed_kn is not None: payload["speed_kn"]=float(speed_kn)
    if yaw_rate_dps is not None: payload["yaw_rate_dps"]=float(yaw_rate_dps)
    if heading_deg is not None: payload["heading_deg"]=float(heading_deg)
    if mode: payload["mode"]=mode
    if payload:
        AUTO_P.write_text(json.dumps({"ts": time.time(), **payload}, ensure_ascii=False, indent=2), encoding="utf-8")
        if AUTOPILOT_URL:
            try: requests.post(AUTOPILOT_URL, json=payload, timeout=2)
            except Exception: pass

@router.post("/test_maneuver")
def test_maneuver(body: dict = Body(...)):
    v = float(body.get("speed_kn", 1.2))
    yaw = float(body.get("yaw_rate_dps", 5.0))
    dur = float(body.get("duration_s", 3.0))
    if dur <= 0 or dur > 30:
        raise HTTPException(status_code=400, detail="duration_s fuera de rango (0–30)")
    def _go():
        _apply(speed_kn=v, yaw_rate_dps=yaw, mode="test_maneuver")
        time.sleep(dur)
        _apply(speed_kn=0.0, yaw_rate_dps=0.0, mode="hold")
    threading.Thread(target=_go, daemon=True).start()
    return {"ok": True, "applied": {"speed_kn": v, "yaw_rate_dps": yaw, "duration_s": dur}}


from fastapi import Query
import datetime as _dt

GPS_LOG = pathlib.Path("logs/sensors.ndjson")

def _read_last_gps():
    if not GPS_LOG.exists(): return None
    try:
        with GPS_LOG.open("rb") as f:
            try: f.seek(-4096, 2)
            except Exception: f.seek(0,0)
            lines = f.readlines()[-50:]
        for line in reversed(lines):
            try:
                j = json.loads(line.decode("utf-8"))
                gps = j.get("gps")
                if gps and "lat" in gps and "lon" in gps:
                    return float(gps["lat"]), float(gps["lon"])
            except Exception:
                pass
    except Exception:
        pass
    return None

@router.post("/loiter")
def loiter(body: dict):
    lat = body.get("lat"); lon = body.get("lon")
    if lat is None or lon is None:
        pos = _read_last_gps()
        if pos: lat, lon = pos
    radius_m = float(body.get("radius_m", 20.0))
    duration_s = float(body.get("duration_s", 900.0))  # 15 min por defecto
    if duration_s <= 0 or duration_s > 7200:
        raise HTTPException(status_code=400, detail="duration_s fuera de rango (0–7200)")
    payload = {"mode":"loiter", "lat": lat, "lon": lon, "radius_m": radius_m, "duration_s": duration_s}
    # persistir y notificar
    AUTO_P.write_text(json.dumps({"ts": time.time(), **payload}, ensure_ascii=False, indent=2), encoding="utf-8")
    if AUTOPILOT_URL:
        try: requests.post(AUTOPILOT_URL, json=payload, timeout=2)
        except Exception: pass
    return {"ok": True, "applied": payload, "ts_local": _dt.datetime.now().isoformat()}


@router.post("/set_route")
def set_route(body: dict = Body(...)):
    wps = body.get("waypoints")
    if not isinstance(wps, list) or len(wps)<2:
        raise HTTPException(status_code=400, detail="se requieren >=2 waypoints")
    payload = {"mode": "set_route", "waypoints": wps}
    AUTO_P.write_text(json.dumps({"ts": time.time(), **payload}, ensure_ascii=False, indent=2), encoding="utf-8")
    if AUTOPILOT_URL:
        try: requests.post(AUTOPILOT_URL, json=payload, timeout=2)
        except Exception: pass
    return {"ok": True, "waypoints": len(wps)}

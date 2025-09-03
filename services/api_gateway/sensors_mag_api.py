
from fastapi import APIRouter, Body, Request, HTTPException
from typing import Any, Dict
import pathlib, json
from libs.navigation.estimation.heading_fusion import HeadingFusion
from libs.sensors.magnetometer import MagCal

router = APIRouter(prefix="/sensors/mag", tags=["sensors-mag"])
HF = HeadingFusion()

@router.get("/heading")
def get_heading():
    # Nota: En entorno real, acc/gyro vendrían de IMU; aquí placeholder accesible por ficheros (si existen).
    def read_acc():
        p = pathlib.Path("logs/accel.ndjson")
        if p.exists():
            try:
                j = json.loads(p.read_text(encoding="utf-8").strip().splitlines()[-1])
                return (float(j["ax"]), float(j["ay"]), float(j["az"]))
            except Exception: pass
        return (0.0,0.0,1.0)
    def read_cog():
        p = pathlib.Path("logs/gnss.ndjson")
        if p.exists():
            try:
                j = json.loads(p.read_text(encoding="utf-8").strip().splitlines()[-1]) # {'cog_deg': ...}
                import math
                return math.radians(float(j.get("cog_deg")))
            except Exception: pass
        return None
    st = HF.update(acc=read_acc(), gyro_z=None, gnss_cog_rad=read_cog())
    return {"yaw_deg": (st.yaw_rad*180.0/3.141592653589793), "source": st.source, "quality": st.quality}

@router.get("/calibration")
def get_calibration():
    c = MagCal.load()
    return {"bias": list(c.bias), "M": [list(c.M[0]), list(c.M[1]), list(c.M[2])]}

@router.put("/calibration")
def put_calibration(body: Dict[str,Any] = Body(...)):
    try:
        b = body.get("bias") or [0,0,0]
        M = body.get("M") or [[1,0,0],[0,1,0],[0,0,1]]
        cal = MagCal(bias=(float(b[0]),float(b[1]),float(b[2])),
                     M=( (float(M[0][0]),float(M[0][1]),float(M[0][2])),
                         (float(M[1][0]),float(M[1][1]),float(M[1][2])),
                         (float(M[2][0]),float(M[2][1]),float(M[2][2])) ))
        cal.save()
        return {"ok": True}
    except Exception as e:
        raise HTTPException(400, f"cal inválida: {e}")


from libs.sensors.mag_calibration import MagSamples, solve_simple, SAMPLES_FILE

@router.post("/calibration/start")
def calib_start():
    ms = MagSamples.load(); ms.clear(); ms.save()
    return {"ok": True, "count": 0}

@router.post("/calibration/add")
def calib_add(body: Dict[str,Any] = Body(None)):
    ms = MagSamples.load()
    if body and all(k in body for k in ("mx","my","mz")):
        ms.add(body["mx"], body["my"], body["mz"])
    else:
        # intentar leer última de logs/mag_raw.ndjson
        import pathlib, json as _json
        p = pathlib.Path("logs/mag_raw.ndjson")
        if not p.exists():
            raise HTTPException(400, "no hay logs/mag_raw.ndjson ni cuerpo mx,my,mz")
        try:
            ln = p.read_text(encoding="utf-8").strip().splitlines()[-1]
            j = _json.loads(ln)
            ms.add(j["mx"], j["my"], j["mz"])
        except Exception as e:
            raise HTTPException(400, f"no se pudo leer muestra: {e}")
    ms.save()
    return {"ok": True, "count": len(ms.pts)}

@router.get("/calibration/status")
def calib_status():
    ms = MagSamples.load()
    return {"count": len(ms.pts)}

@router.post("/calibration/solve")
def calib_solve():
    ms = MagSamples.load()
    if len(ms.pts) < 16: raise HTTPException(400, "se requieren >=16 muestras")
    res = solve_simple(ms)
    # guardar a mag_cal.yaml
    from libs.sensors.magnetometer import MagCal
    cal = MagCal(bias=res.bias, M=res.M); cal.save()
    return {"ok": True, "bias": list(res.bias), "M": [list(res.M[0]), list(res.M[1]), list(res.M[2])], "residual_rms": res.residual_rms, "anisotropy": res.anisotropy}


# --- Auto captura ---
import threading, time, uuid
from libs.sensors.mag_calibration import MagSamples, solve_simple, SAMPLES_FILE

_AUTO = {"running": False, "stop": False, "count": 0, "until": 0.0, "interval": 0.1, "sid": None}

def _read_last_mag():
    import pathlib, json as _json
    p = pathlib.Path("logs/mag_raw.ndjson")
    if not p.exists(): return None
    try:
        ln = p.read_text(encoding="utf-8").strip().splitlines()[-1]
        j = _json.loads(ln)
        return float(j["mx"]), float(j["my"]), float(j["mz"])
    except Exception:
        return None

def _auto_loop(interval: float, until_ts: float):
    ms = MagSamples.load()
    _AUTO["count"] = len(ms.pts)
    while (not _AUTO["stop"]) and (time.time() < until_ts):
        v = _read_last_mag()
        if v is not None:
            ms.add(*v); _AUTO["count"] += 1
            ms.save()
        time.sleep(interval)
    _AUTO["running"] = False

@router.post("/calibration/auto_start")
def auto_start(body: Dict[str,Any] = Body(...)):
    dur = float(body.get("duration_sec", 30))
    interval = float(body.get("interval_ms", 100))/1000.0
    if _AUTO["running"]:
        raise HTTPException(409, "ya en ejecución")
    _AUTO.update({"running": True, "stop": False, "count": 0, "until": time.time()+dur, "interval": interval})
    th = threading.Thread(target=_auto_loop, args=(interval, _AUTO["until"]), daemon=True)
    th.start()
    post_audit({'type':'mag_auto_start','duration_sec': dur, 'interval_ms': body.get('interval_ms',100)})
    return {"ok": True, "until": _AUTO["until"], "interval": interval}

@router.get("/calibration/auto_status")
def auto_status():
    return {"running": _AUTO["running"], "count": _AUTO["count"], "eta": max(0.0, _AUTO["until"]-time.time()) if _AUTO["running"] else 0.0}

@router.post("/calibration/auto_stop")
def auto_stop():
    _AUTO["stop"] = True
    post_audit({'type':'mag_auto_stop'})
    return {"ok": True}

@router.get("/calibration/quality_live")
def quality_live():
    ms = MagSamples.load()
    q = None; residual=None; aniso=None
    if len(ms.pts) >= 16:
        try:
            res = solve_simple(ms)
            residual = res.residual_rms
            aniso = res.anisotropy
            # score 0..1 (promedio simple de dos métricas normalizadas)
            q_res = max(0.0, min(1.0, 1.0 - residual/0.2))
            q_an  = max(0.0, min(1.0, 1.0 - aniso/1.0))
            q = 0.5*(q_res + q_an)
        except Exception:
            pass
    # evaluar cruce de umbral
    try:
        import yaml
        y = yaml.safe_load(pathlib.Path('data/configs/sensors.yaml').read_text(encoding='utf-8')) or {}
        qmin = float(y.get('mag_quality_min', 0.6))
        q_up = float(y.get('mag_quality_up', max(0.65, qmin)))
        q_down = float(y.get('mag_quality_down', min(0.55, qmin)))
        if q_down >= q_up: q_down = max(0.0, q_up - 0.1)
    except Exception:
        qmin = 0.6; q_up=0.65; q_down=0.55
    prev = _get_prev_state()
    sid = _AUTO.get('sid')
    # reset de sesión: si cambia sid, reiniciar estado
    if prev.get('sid') != sid:
        _set_prev_state(-1.0, sid=sid, state=None)
        prev = _get_prev_state()
    if q is not None:
        crossed = None
        state = prev.get('state')
        if state == 'below':
            if q >= q_up: state='above'; crossed='up'
        elif state == 'above':
            if q < q_down: state='below'; crossed='down'
        else:
            # inicializar estado sin disparar evento
            state = 'above' if q >= q_up else ('below' if q < q_down else None)
        _set_prev_state(q, sid=sid, state=state)
        if crossed:
            post_audit({'type':'mag_quality_threshold', 'dir': crossed, 'q': q, 'q_up': q_up, 'q_down': q_down, 'sid': sid})
    return {"samples": len(ms.pts), "quality": q, "residual_rms": residual, "anisotropy": aniso, "q_up": q_up, "q_down": q_down, "sid": sid}


import requests, os
AUD_URL = os.environ.get("REPORT_SERVICE_PROXY", "http://api_gateway:8000/audit/append")
def post_audit(ev: dict):
    try:
        requests.post(AUD_URL, json=ev, timeout=2)
    except Exception:
        pass


MAG_STATE_FILE = pathlib.Path("data/runtime/mag_quality_state.json")
def _get_prev_state()->float:
    try:
        if MAG_STATE_FILE.exists():
            j = json.loads(MAG_STATE_FILE.read_text(encoding="utf-8"))
            return float(j.get("last_q", -1.0))
    except Exception:
        pass
    return -1.0

def _set_prev_state(q: float):
    MAG_STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    MAG_STATE_FILE.write_text(json.dumps({"last_q": q, "ts": time.time()}), encoding="utf-8")


from fastapi import APIRouter, HTTPException
import os, httpx
router = APIRouter()
SENSORSD_URL = os.getenv("SENSORSD_URL","http://app_sensorsd:18003")
@router.get("/sensors/mag")
async def sensors_mag():
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{SENSORSD_URL}/sensors/mag")
            r.raise_for_status()
            return r.json()
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))

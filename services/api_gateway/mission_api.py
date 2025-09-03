
from fastapi import APIRouter, HTTPException, Query
import pathlib, json

router = APIRouter(prefix="/mission", tags=["mission"])
ACTIVE = pathlib.Path("data/runtime/active_route.geojson")
LOG1 = pathlib.Path("logs/telem.ndjson")
LOG2 = pathlib.Path("logs/sensors.ndjson")

@router.get("/active_route")
def active_route():
    if not ACTIVE.exists():
        raise HTTPException(404, "sin ruta activa")
    return json.loads(ACTIVE.read_text(encoding="utf-8"))

@router.get("/track_span")
def track_span():
    log = LOG1 if LOG1.exists() else LOG2
    if not log.exists():
        raise HTTPException(404, "sin logs de telemetría")
    def first_ts():
        try:
            with log.open("rb") as f:
                f.seek(0,0)
                for _ in range(5000):
                    ln = f.readline()
                    if not ln: break
                    try:
                        j=json.loads(ln.decode("utf-8"))
                        ts=j.get("ts")
                        if ts: return float(ts)
                    except Exception:
                        continue
        except Exception:
            pass
        return None
    def last_ts():
        try:
            with log.open("rb") as f:
                try:
                    f.seek(-1024*1024, 2)
                except Exception:
                    f.seek(0,0)
                lines = f.readlines()[-5000:]
            for ln in reversed(lines):
                try:
                    j=json.loads(ln.decode("utf-8"))
                    ts=j.get("ts")
                    if ts: return float(ts)
                except Exception:
                    continue
        except Exception:
            pass
        return None
    a=first_ts(); b=last_ts()
    if not a or not b:
        raise HTTPException(404, "no hay ts válidos")
    return {"ts_min": a, "ts_max": b}

@router.get("/track")
def track(limit:int=15000, start_ts: float | None = None, end_ts: float | None = None, step:int=1):
    log = LOG1 if LOG1.exists() else LOG2
    if not log.exists():
        raise HTTPException(404, "sin logs de telemetría")
    coords = []
    def ok_ts(ts):
        if start_ts is not None and ts < start_ts: return False
        if end_ts is not None and ts > end_ts: return False
        return True
    with log.open("rb") as f:
        try:
            f.seek(-1024*1024, 2)  # ~1MB hacia atrás
        except Exception:
            f.seek(0,0)
        lines = f.readlines()
    n=0
    for ln in lines:
        try:
            j = json.loads(ln.decode("utf-8"))
            ts = float(j.get("ts", 0.0))
            if not ok_ts(ts): continue
            gps = j.get("gps") or j.get("GNSS") or {}
            lat = gps.get("lat"); lon = gps.get("lon")
            if lat is not None and lon is not None:
                if step>1 and (n % step)!=0:
                    n += 1; continue
                coords.append([float(lon), float(lat)])
                if len(coords)>=limit: break
                n += 1
        except Exception:
            continue
    if len(coords)<2:
        raise HTTPException(404, "no hay puntos suficientes en ventana seleccionada")
    return {
        "type":"FeatureCollection",
        "features":[
            {"type":"Feature","properties":{"type":"track","count": len(coords)}, "geometry":{"type":"LineString","coordinates": coords}}
        ]
    }

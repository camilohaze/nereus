
from fastapi import APIRouter, HTTPException, Query
import requests, yaml, pathlib, time

router = APIRouter(prefix="/timeline", tags=["timeline"])

CFG = yaml.safe_load(pathlib.Path("data/configs/api_gateway.yaml").read_text(encoding="utf-8"))
TELEM_URL = CFG["telem_ingest"]["url"].rstrip("/")
TELEM_TOKEN = CFG["telem_ingest"]["token"]
ALERTS_URL = CFG["alerts"]["url"].rstrip("/")

def _q_telem(device_id: str|None, limit: int):
    headers = {"Authorization": f"Bearer {TELEM_TOKEN}"}
    r = requests.get(f"{TELEM_URL}/query", params={"device_id":device_id, "limit":limit}, headers=headers, timeout=5)
    r.raise_for_status()
    return r.json().get("rows", [])

@router.get("")
def build_timeline(device_id: str|None = Query(default=None), limit: int = Query(default=200, ge=1, le=2000)):
    rows = _q_telem(device_id, limit)
    events=[]
    for r in rows:
        p = r.get("payload", {}); s = p.get("sensors", {})
        # Reglas locales rápidas
        t = s.get("th",{}).get("temp_c"); rh = s.get("th",{}).get("rh_pct")
        if t is not None and t>60: events.append({"ts": r["ts"], "kind":"overtemp", "val":t})
        if rh is not None and rh>95: events.append({"ts": r["ts"], "kind":"overhumid", "val":rh})
        pm = p.get("sensors",{}).get("proximity_min_m")
        if pm is not None and pm<0.8: events.append({"ts": r["ts"], "kind":"proximity_low", "val":pm})
        # GPS (para mapa/timeline)
        g = p.get("gps",{})
        if g.get("lat") is not None and g.get("lon") is not None:
            events.append({"ts": r["ts"], "kind":"gps", "lat": g["lat"], "lon": g["lon"]})
    # Orden temporal ascendente
    events.sort(key=lambda e: e["ts"])
    return {"device_id": device_id, "events": events}

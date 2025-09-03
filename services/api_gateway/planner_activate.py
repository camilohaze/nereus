
from fastapi import APIRouter, Body, HTTPException
import json, pathlib, time, requests

router = APIRouter(prefix="/planner", tags=["planner-activate"])
ALT = pathlib.Path("data/runtime/alt_routes.geojson")
ACTIVE = pathlib.Path("data/runtime/active_route.geojson")
AUTO = pathlib.Path("data/runtime/autopilot_cmd.json")
AUTOPILOT_URL = "http://api_gateway:8000"  # loopback para llamar /nav/set_route

def _extract_variant(gj: dict, variant: int):
    feats = [f for f in gj.get("features",[]) if f.get("properties",{}).get("variant")==variant]
    if not feats: return None
    return feats[0]

@router.post("/activate")
def activate(body: dict = Body(...)):
    variant = int(body.get("variant", 1))
    if not ALT.exists():
        raise HTTPException(404, "no hay alt_routes.geojson")
    gj = json.loads(ALT.read_text(encoding="utf-8"))
    feat = _extract_variant(gj, variant)
    if not feat: raise HTTPException(400, "variant inexistente")
    ACTIVE.write_text(json.dumps(feat, ensure_ascii=False, indent=2), encoding="utf-8")
    # Convertir a lista de waypoints [ {lat,lon}, ... ]
    coords = feat["geometry"]["coordinates"]
    wps = [{"lat": float(lat), "lon": float(lon)} for lon, lat in coords]
    # Publicar a autopiloto (si nav_control soporta set_route lo usará; si no, persistimos cmd)
    payload = {"mode":"set_route", "waypoints": wps}
    AUTO.write_text(json.dumps({"ts": time.time(), **payload}, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        requests.post(AUTOPILOT_URL+"/nav/set_route", json=payload, timeout=1)
    except Exception:
        pass
    return {"ok": True, "variant": variant, "waypoints": len(wps)}

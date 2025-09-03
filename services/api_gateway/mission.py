from __future__ import annotations


from fastapi import APIRouter, Body, HTTPException
from typing import Dict, Any, List
import pathlib, json, time, uuid, requests, yaml

router = APIRouter(prefix="/mission", tags=["mission"])
ROOT = pathlib.Path("data/missions"); ROOT.mkdir(parents=True, exist_ok=True)

CFG = yaml.safe_load(pathlib.Path("data/configs/api_gateway.yaml").read_text(encoding="utf-8"))
PLANNER_URL = "http://route_planner_qgis:8001"  # si lo levantas aparte
TELEM_URL = CFG["telem_ingest"]["url"].rstrip("/")
TELEM_TOKEN = CFG["telem_ingest"]["token"]

def _save(path: pathlib.Path, obj: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

def _load(path: pathlib.Path)->dict:
    return json.loads(path.read_text(encoding="utf-8"))

def _mission_path(mid: str)->pathlib.Path: return ROOT/f"{mid}.json"
def _state_path(mid: str)->pathlib.Path: return ROOT/f"{mid}.state.json"
def _ctl_path(mid: str)->pathlib.Path: return ROOT/f"{mid}.ctl.json"

@router.get("/list")
def list_missions()->List[str]:
    return sorted([p.stem.replace(".state","") for p in ROOT.glob("*.json") if not p.name.endswith(".state.json") and not p.name.endswith(".ctl.json")])

@router.get("/status/{mid}")
def status(mid: str)->Dict[str,Any]:
    mp=_mission_path(mid); sp=_state_path(mid)
    if not mp.exists(): raise HTTPException(status_code=404, detail="No existe misión")
    mission=_load(mp)
    state=_load(sp) if sp.exists() else {"state":"new","progress":0.0}
    return {"mission": mission, "state": state}

@router.post("/submit")
def submit(body: Dict[str,Any] = Body(...))->Dict[str,Any]:
    # body: {name?, device_id, waypoints: [[lat,lon],...], nogo_geojson?}
    wps = body.get("waypoints") or []
    dev = str(body.get("device_id","")).strip()
    if len(wps) < 2: raise HTTPException(status_code=400, detail="Se requieren >=2 waypoints")
    if not dev: raise HTTPException(status_code=400, detail="device_id requerido")
    name = (body.get("name") or f"mission_{int(time.time())}").strip()

    # Intentar planner externo (opcional)
    legs=[]; total_cost=0.0
    try:
        r = requests.post(f"{PLANNER_URL}/plan", json={"waypoints": wps, "nogo_geojson": body.get("nogo_geojson")}, timeout=5)
        if r.ok:
            out = r.json(); legs = out.get("legs",[]); total_cost = float(out.get("total_cost",0))
        else:
            raise RuntimeError(str(r.status_code))
    except Exception:
        # Plan simple directo
        import math
        for (la1,lo1),(la2,lo2) in zip(wps[:-1],wps[1:]):
            d = math.hypot(la2-la1, lo2-lo1)
            legs.append({"from":(la1,lo1),"to":(la2,lo2),"dist":d,"cost":d})
            total_cost += d

    mid = str(uuid.uuid4())[:8]
    mission = {
        "id": mid,
        "name": name,
        "device_id": dev,
        "waypoints": wps,
        "legs": legs,
        "total_cost": total_cost,
        "created_ts": time.time(),
        "constraints": {
            "speed_kn": float(body.get("speed_kn", 1.5)),
            "max_depth_m": float(body.get("max_depth_m", 20.0)),
            "cargo_kg_max": 50.0
        }
    }
    _save(_mission_path(mid), mission)
    _save(_state_path(mid), {"state":"planned","progress":0.0,"current_leg":0})
    return {"ok": True, "mission_id": mid, "mission": mission}

@router.post("/start/{mid}")
def start(mid: str)->Dict[str,Any]:
    mp=_mission_path(mid); sp=_state_path(mid); cp=_ctl_path(mid)
    if not mp.exists(): raise HTTPException(status_code=404, detail="No existe misión")
    state={"state":"running","progress":0.0,"current_leg":0,"started_ts": time.time()}
    _save(sp, state)
    _save(cp, {"stop": False})
    return {"ok": True, "state": state}

@router.post("/stop/{mid}")
def stop(mid: str)->Dict[str,Any]:
    cp=_ctl_path(mid)
    if not cp.exists(): _save(cp, {"stop": True})
    else:
        ctl=_load(cp); ctl["stop"]=True; _save(cp, ctl)
    return {"ok": True}

@router.get("/gps_latest/{device_id}")
def gps_latest(device_id: str)->Dict[str,Any]:
    headers={"Authorization": f"Bearer {TELEM_TOKEN}"}
    try:
        r = requests.get(f"{TELEM_URL}/query", params={"device_id":device_id, "limit":1}, headers=headers, timeout=5)
        r.raise_for_status()
        rows = r.json().get("rows",[])
        if not rows: return {"ok": False}
        p = rows[0].get("payload",{}); gps=p.get("gps",{})
        return {"ok": True, "gps": gps, "ts": rows[0].get("ts")}
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

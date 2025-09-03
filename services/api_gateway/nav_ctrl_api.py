
from fastapi import APIRouter, Body, Request, HTTPException
import pathlib, json, yaml, time, requests, os
from libs.navigation.control.gains import resolve_profile, set_active_profile

router = APIRouter(prefix="/nav", tags=["nav-ctrl"])
AUD_URL = os.environ.get('REPORT_SERVICE_PROXY', 'http://api_gateway:8000/audit/append')
PROFILES_CFG = pathlib.Path('data/configs/nav_profiles.yaml')
STATE_FILE   = pathlib.Path('data/runtime/nav_profile_state.json')
GAINS_FILE   = pathlib.Path('data/runtime/gains_effective.json')

def _audit(ev: dict):
    try: requests.post(AUD_URL, json=ev, timeout=2)
    except Exception: pass

@router.get("/profiles")
def list_profiles():
    y = yaml.safe_load(PROFILES_CFG.read_text(encoding='utf-8')) if PROFILES_CFG.exists() else {}
    eff, g = resolve_profile()
    return {"config": y, "effective": {"name": eff, "gains": json.loads(GAINS_FILE.read_text(encoding='utf-8')) if GAINS_FILE.exists() else None}}

@router.put("/profiles/active")
def set_profile(body: dict = Body(...)):
    name = (body.get("name") or "").strip()
    try:
        eff = set_active_profile(name)
        _audit({"type":"nav_profile_set", "active": name, "effective": eff})
    except Exception as e:
        raise HTTPException(400, f"perfil inválido: {e}")
    return {"ok": True, "active": name, "effective": eff}


STATS_FILE = pathlib.Path('data/runtime/mission_profile_stats.json')
MISSION_FILE = pathlib.Path('data/runtime/mission_state.json')

def _mission_id():
    if MISSION_FILE.exists():
        try:
            j = json.loads(MISSION_FILE.read_text(encoding='utf-8'))
            return j.get('mission_id') or j.get('id') or 'default'
        except Exception:
            return 'default'
    return 'default'

@router.get("/profiles/stats")
def profile_stats():
    mid = _mission_id()
    if not STATS_FILE.exists(): return {"mission_id": mid, "stats": {"total_changes":0,"by_transition":{}}}
    try:
        js = json.loads(STATS_FILE.read_text(encoding='utf-8'))
        return {"mission_id": mid, "stats": js.get(mid) or {"total_changes":0,"by_transition":{}}}
    except Exception:
        return {"mission_id": mid, "stats": {"total_changes":0,"by_transition":{}}}

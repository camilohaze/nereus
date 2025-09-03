
from fastapi import APIRouter, Body, Request, HTTPException
import yaml, pathlib

from .security import require_role
from .audit_utils import audit_write

router = APIRouter(prefix="/health", tags=["health-policy"])
POLICY_PATH = pathlib.Path("data/configs/health_policy.yaml")

@router.get("/policy")
def get_policy():
    if not POLICY_PATH.exists():
        raise HTTPException(404, "no policy file")
    return yaml.safe_load(POLICY_PATH.read_text(encoding="utf-8"))

@router.put("/policy")
def update_policy(request: Request, body: dict = Body(...)):
    require_role(request, "admin")
    if not isinstance(body, dict):
        raise HTTPException(400, "body debe ser objeto")
    # Normalizar llaves permitidas
    allowed = {"require_assets","ok_rate_min","allow_override"}
    upd = {k: body[k] for k in body if k in allowed}
    # Validaciones sencillas
    if "ok_rate_min" in upd:
        try:
            v = float(upd["ok_rate_min"])
            if v<0 or v>100: raise ValueError()
            upd["ok_rate_min"] = v
        except Exception:
            raise HTTPException(400, "ok_rate_min debe ser 0..100")
    if "require_assets" in upd:
        upd["require_assets"] = bool(upd["require_assets"])
    if "allow_override" in upd:
        upd["allow_override"] = bool(upd["allow_override"])
    # Merge y guardar
    cur = {}
    if POLICY_PATH.exists():
        cur = yaml.safe_load(POLICY_PATH.read_text(encoding="utf-8")) or {}
    before = dict(cur)
    cur.update(upd)
    POLICY_PATH.parent.mkdir(parents=True, exist_ok=True)
    POLICY_PATH.write_text(yaml.safe_dump(cur, sort_keys=False), encoding="utf-8")
    audit_write(request, "policy.update", {"before": before, "after": cur, "edited": list(upd.keys())})
    return cur


import requests, os, time, hashlib, json as _json
AUD_URL = os.environ.get("REPORT_SERVICE_PROXY", "http://api_gateway:8000/audit/append")

def post_audit(ev: dict):
    try:
        requests.post(AUD_URL, json=ev, timeout=3)
    except Exception:
        pass

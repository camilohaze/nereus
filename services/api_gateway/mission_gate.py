
from fastapi import APIRouter, Body, HTTPException, Header
from typing import Any, Dict, Optional
from apps.controller.mission_control import start_mission, force_start, gate_status
from .audit_utils import audit_write

router = APIRouter(prefix="/mission", tags=["mission-gate"])

@router.get("/gate_status")
def _gate_status():
    return gate_status()

@router.post("/start")
def _start_mission(body: Dict[str, Any] = Body(...), request: Request = None):
    resp = start_mission(body or {})
    audit_write(request, "mission.start", {"blocked": resp.blocked, "reasons": resp.reasons, "policy": resp.policy, "plan": body.get("plan_id")})
    if resp.blocked:
        raise HTTPException(status_code=409, detail={"blocked": True, "reasons": resp.reasons, "policy": resp.policy})
    return {"started": True, "ts": resp.ts}

@router.post("/override_start")
def _override_start(body: Dict[str, Any] = Body(...), x_reason: Optional[str] = Header(default=None), request: Request = None):
    reason = x_reason or body.get("reason") or "no_reason"
    resp = force_start(body or {}, reason)
    audit_write(request, "mission.override", {"blocked": resp.blocked, "reasons": resp.reasons, "reason": reason, "plan": body.get("plan_id")})
    if resp.blocked:
        raise HTTPException(status_code=403, detail={"blocked": True, "reasons": resp.reasons, "policy": resp.policy})
    return {"started": True, "override": True, "reason": reason, "ts": resp.ts}


import requests, os, time
AUD_URL = os.environ.get("REPORT_SERVICE_PROXY", "http://api_gateway:8000/audit/append")

def post_audit(ev: dict):
    try:
        requests.post(AUD_URL, json=ev, timeout=3)
    except Exception:
        pass

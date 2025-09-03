
from fastapi import APIRouter, Request, Body, HTTPException
from fastapi.responses import JSONResponse
import requests, os, time
from .security import identity_from_request

router = APIRouter(prefix="/audit", tags=["audit"])
REPORT_SVC = os.environ.get("REPORT_SERVICE_URL", "http://report_service:8080")

@router.post("/append")
def append(request: Request, body: dict = Body(...)):
    ev = dict(body or {})
    ev.setdefault("ts", time.time())
    ev.setdefault("actor", identity_from_request(request))
    try:
        r = requests.post(f"{REPORT_SVC}/audit/append", json=ev, timeout=4)
        return JSONResponse(status_code=r.status_code, content=r.json())
    except Exception as e:
        raise HTTPException(503, f"report_service no disponible: {e}")

@router.get("/list")
def list_(limit: int = 200):
    try:
        r = requests.get(f"{REPORT_SVC}/audit/list", params={"limit": limit}, timeout=4)
        return JSONResponse(status_code=r.status_code, content=r.json())
    except Exception as e:
        raise HTTPException(503, f"report_service no disponible: {e}")

@router.get("/stats")
def stats():
    try:
        r = requests.get(f"{REPORT_SVC}/audit/stats", timeout=4)
        return JSONResponse(status_code=r.status_code, content=r.json())
    except Exception as e:
        raise HTTPException(503, f"report_service no disponible: {e}")

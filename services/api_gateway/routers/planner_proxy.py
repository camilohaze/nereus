from __future__ import annotations

from fastapi import APIRouter, HTTPException, Body
import os, httpx

router = APIRouter()

MULTI_URL = f"{os.getenv('PLANNER_URL', 'http://service_router_planner:8000').rstrip('/')}/multi"
QGIS_URL = f"{os.getenv('PLANNER_URL', 'http://service_router_planner:8000').rstrip('/')}/qgis"

async def _post_json(url: str, path: str, payload: dict) -> httpx.Response:
    async with httpx.AsyncClient(timeout=15.0) as client:
        return await client.post(url + path, json=payload)

@router.post("/route")
async def route_default(body: dict = Body(...)):
    # Default: multi
    try:
        r = await _post_json(MULTI_URL, "/routes/plan", body)
        if r.status_code >= 400:
            raise HTTPException(status_code=r.status_code, detail=r.text)
        out = r.json()
        return {"ok": True, "driver": "multi", "route": out}
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"planner multi unavailable: {e}")

@router.post("/qgis/route")
async def route_qgis(body: dict = Body(...)):
    # Try QGIS, fallback to multi on 5xx/connect error
    try:
        r = await _post_json(QGIS_URL, "/qgis/routes/plan", body)
        if 200 <= r.status_code < 300:
            return {"ok": True, "driver": "qgis", "route": r.json()}
        # On 4xx we propagate (bad request), on 5xx we fallback
        if 400 <= r.status_code < 500:
            raise HTTPException(status_code=r.status_code, detail=r.text)
    except httpx.RequestError:
        # connection issue => fallback
        pass
    # fallback to multi
    try:
        r = await _post_json(MULTI_URL, "/routes/plan", body)
        if r.status_code >= 400:
            raise HTTPException(status_code=r.status_code, detail=r.text)
        return {"ok": True, "driver": "multi(fallback)", "route": r.json()}
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"both planners unavailable: {e}")

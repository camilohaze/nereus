import os, time, httpx
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/api/energy", tags=["energy"])

ENERGYD_URL = os.environ.get("ENERGYD_URL", "http://energyd:9000")

@router.get("/summary")
async def summary():
    url = f"{ENERGYD_URL}/v1/summary"
    try:
        async with httpx.AsyncClient(timeout=3.0) as c:
            r = await c.get(url)
        r.raise_for_status()
        return JSONResponse(r.json())
    except Exception as e:
        # Fallback: respuesta mínima con 503
        raise HTTPException(status_code=503, detail=f"energyd unavailable: {e}")

@router.get("/timeseries")
async def timeseries(window: str = Query("72h")):
    url = f"{ENERGYD_URL}/v1/timeseries?window={window}"
    try:
        async with httpx.AsyncClient(timeout=4.0) as c:
            r = await c.get(url)
        r.raise_for_status()
        return JSONResponse(r.json())
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"energyd unavailable: {e}")

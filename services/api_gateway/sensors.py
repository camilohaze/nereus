
from fastapi import APIRouter, Body, HTTPException
from libs.sensors.th import THSensor
from libs.sensors.proximity import ProximityRing
from libs.common.errors import HardwareNotAvailable, ConfigurationError

router = APIRouter(prefix="/sensors", tags=["sensors"])

@router.get("/th")
def read_th(backend: str|None = None):
    try:
        th = THSensor(backend)
        t,h = th.read()
        return {"temp_c": t, "rh_pct": h, "backend": backend or "env"}
    except (HardwareNotAvailable, ConfigurationError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/proximity")
def read_proximity(body: dict = Body(...)):
    try:
        ring = ProximityRing(backend=str(body.get("backend")), count=int(body.get("count",8)), **{k:v for k,v in body.items() if k not in ("backend","count")})
        return {"dist_m": ring.read_all(), "min_m": ring.min_distance(), "backend": ring.backend}
    except (HardwareNotAvailable, ConfigurationError) as e:
        raise HTTPException(status_code=400, detail=str(e))

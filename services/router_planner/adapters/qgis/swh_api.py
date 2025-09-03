
from fastapi import APIRouter, Query
from libs.maps.swh_cost import swh_penalty

router = APIRouter(prefix="/swh", tags=["planner-swh"])

@router.get("/penalty")
def penalty(lat: float = Query(...), lon: float = Query(...)):
    p = swh_penalty(lat, lon)
    return {"lat": lat, "lon": lon, "penalty": p}

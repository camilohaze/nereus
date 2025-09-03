
from fastapi import APIRouter, Query
from libs.maps.coverage import find_coverage, sample_coverage

router = APIRouter(prefix="/coverage", tags=["coverage"])

@router.get("/sample")
def sample(lat: float = Query(...), lon: float = Query(...)):
    cov = find_coverage("data/maps/comms")
    vals = sample_coverage(cov, lat, lon)
    return {"lat": lat, "lon": lon, **vals}

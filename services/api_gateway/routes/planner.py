from fastapi import APIRouter, Query
from typing import Tuple
from apps.navstack.planner import Planner

router = APIRouter(prefix="/planner", tags=["planner"])
planner = Planner()

@router.get("/candidates")
def candidates(lat0:float = Query(6.24), lon0:float = Query(-75.58),
               lat1:float = Query(10.4), lon1:float = Query(-75.5),
               limit:int = Query(5)):
    routes = planner.candidates((lon0,lat0), (lon1,lat1), k=limit)
    # Regresa FeatureCollection
    fc = {"type":"FeatureCollection","features":routes}
    return {"routes":[{"geojson":f} for f in routes], "geojson": fc}

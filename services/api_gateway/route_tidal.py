
from fastapi import APIRouter, Body
from libs.navigation.planner_tidal import plan_with_tides
router = APIRouter(prefix="/route", tags=["route+"])
@router.post("/plan_tidal")
def plan_tidal(body: dict = Body(...)):
    wps = [(float(a),float(b)) for a,b in body.get("waypoints", [])]
    return plan_with_tides(wps, body.get("tide_table", []), int(body.get("epoch", 0)), body.get("weights", {"time":1.0}))

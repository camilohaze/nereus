from fastapi import APIRouter, Body
from typing import Dict, Any
from libs.energy.forecast_grib_total import eta_energy

router = APIRouter(prefix="/planner", tags=["planner"])

@router.post("/eta_energy")
def eta_energy_calc(route: Dict[str,Any] = Body(...), v_kn: float = 1.4, start_hour_local: float = 12.0):
    res = eta_energy(route, v_kn, start_hour_local)
    return {"ok": True, **res}

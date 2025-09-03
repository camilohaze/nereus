
from fastapi import APIRouter, Body
from libs.utils.cpugov import eco_mode, auto_by_energy
router = APIRouter(prefix="/sys", tags=["sys"])
@router.post("/eco")
def eco(body: dict = Body(...)): return eco_mode(bool(body.get("enable", True)))
@router.post("/eco_auto")
def eco_auto(body: dict = Body(...)): 
    return auto_by_energy(float(body.get("soc",50.0)), float(body.get("solar_forecast_wh", 600.0)))


from fastapi import APIRouter, Body
from libs.energy.forecast_bridge import plan_with_forecast
from libs.logging.metrics import set_gauge

router = APIRouter(prefix="/energy", tags=["energy"])

@router.post("/forecast_real")
def forecast_real(body: dict = Body(...)):
    wh, soc24 = plan_with_forecast(body.get("panel_watts",45.0), body.get("n_panels",6),
                                   body.get("eff",0.9), body.get("load_w",70.0),
                                   body.get("batt_wh", 1024*6), body.get("soc_now",70.0))
    set_gauge('forecast_wh', wh); set_gauge('soc_24h', soc24); return {"wh_day": wh, "soc_24h": soc24}

from fastapi import APIRouter
from libs.energy.load_scheduler import LoadScheduler
from libs.energy.forecast import EnergyWaveForecaster
from typing import Dict

router = APIRouter(prefix="/energy", tags=["energy"])
sched = LoadScheduler()
fc = EnergyWaveForecaster()

@router.post("/schedule")
def schedule(telem: Dict, loads: Dict[str,float]):
    # pronóstico de 24h con paso 1h
    base_h = float(telem.get("local_hour", 12.0))
    series = []
    for i in range(24):
        telem_i = dict(telem); telem_i["local_hour"] = (base_h + i) % 24
        series.append({"energy_balance_wh_h": fc.predict(telem_i)["energy_balance_wh_h"]})
    plan = sched.schedule(telem, series, loads)
    return {"ok": True, "plan": plan, "series": series}

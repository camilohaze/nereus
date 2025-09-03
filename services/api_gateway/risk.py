
from fastapi import APIRouter, Body
from libs.ml.risk_lr import score
from libs.logging.metrics import set_gauge
router = APIRouter(prefix="/ml", tags=["ml"])
@router.post("/risk_score")
def risk_score(body: dict = Body(...)):
    sp=float(body.get("speed_kn",1.6)); ss=float(body.get("sea_state",2)); el=float(body.get("energy_load",0.5))
    p=score(sp, ss, el)
    set_gauge('risk_score', p)
    return {"risk": p}

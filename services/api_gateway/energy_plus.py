
from fastapi import APIRouter, Body
from libs.energy.mppt.sombra_v2 import track
from libs.logging.metrics import set_gauge
router = APIRouter(prefix="/energy", tags=["energy+"])
@router.post("/mppt/sombra_v2")
def sombra_v2(body: dict = Body(...)):
    iv = [(float(v), float(i)) for v,i in body.get("iv", [])]
    temp = body.get("temp_c")
    r = track(iv, temp)
    set_gauge("mppt_p_opt", r["p"], labels={"mode":"sombra_v2"})
    return r

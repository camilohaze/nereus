
from fastapi import APIRouter, Body
from libs.comms.link_qos import adapt_qos
router = APIRouter(prefix="/link", tags=["link"])
@router.post("/qos")
def qos(body: dict = Body(...)):
    return adapt_qos(float(body.get("snr_db",0.0)), int(body.get("retries",0)))

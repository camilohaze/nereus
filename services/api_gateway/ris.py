
from fastapi import APIRouter, Body
from libs.ris.api import RIS
from libs.ris.prioritizer import score as ris_score
router = APIRouter(prefix="/ris", tags=["ris"])
_ris = RIS()  # usa implementación consolidada
@router.post("/score")
def api_ris_score(body: dict = Body(...)):
    return {"priority": ris_score(body.get("packet", {}))}

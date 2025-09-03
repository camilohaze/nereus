
from fastapi import APIRouter, Body
from services.replay.montecarlo import run
router = APIRouter(prefix="/replay", tags=["replay"])
@router.post("/whatif")
def whatif(body: dict = Body(...)):
    return run(int(body.get("samples",200)), float(body.get("base_time_h",10.0)), float(body.get("base_soc",60.0)))

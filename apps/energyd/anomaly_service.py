from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, List, Any
from libs.energy.anomaly import detect

router = APIRouter(prefix="/energy/anomaly", tags=["energy"])

class SeriesReq(BaseModel):
    irr_wm2: List[float] = []
    pv_wh: List[float] = []
    cons_w: List[float] = []
    soc: List[float] = []

@router.post("/detect")
def detect_anom(s: SeriesReq)->Dict[str,Any]:
    return detect(s.model_dump())

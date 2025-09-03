from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict, Any
from libs.health.vibration import analyze_vibration
from libs.health.bioacoustic import analyze_audio

router = APIRouter(prefix="/health/diag", tags=["health-diag"])

class VibReq(BaseModel):
    fs_hz: float
    samples: List[float]

@router.post("/vibration")
def vib(req: VibReq)->Dict[str,Any]:
    return analyze_vibration(req.samples, req.fs_hz)

class AudReq(BaseModel):
    fs_hz: float
    samples: List[float]

@router.post("/audio")
def aud(req: AudReq)->Dict[str,Any]:
    return analyze_audio(req.samples, req.fs_hz)

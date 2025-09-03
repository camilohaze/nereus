
from fastapi import APIRouter, Body
from libs.ml.acoustic_anomaly import score as acoustic_score
router = APIRouter(prefix="/acoustic", tags=["ml"])
@router.post("/score")
def ml_score(body: dict = Body(...)):
    x = body.get("samples", [])
    x = [float(v) for v in x][:4096]
    return {"anomaly": acoustic_score(x)}

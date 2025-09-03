from fastapi import APIRouter, Body
from pathlib import Path
import json
router = APIRouter(prefix="/feature_flags", tags=["feature_flags"])
P = Path("data/configs/feature_flags.json")
@router.get("")
def get():
    return {"flags": json.loads(P.read_text(encoding="utf-8")) if P.exists() else {}}
@router.post("")
def setf(body: dict = Body(...)):
    P.parent.mkdir(parents=True, exist_ok=True)
    P.write_text(json.dumps(body, indent=2), encoding="utf-8")
    return {"ok": True}

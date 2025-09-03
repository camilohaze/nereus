
from fastapi import APIRouter, Body
import json, pathlib, time, random

router = APIRouter(prefix="/ota", tags=["ota"])
STATE = pathlib.Path("data/runtime/ota_state.json")

@router.post("/rollout")
def rollout(body: dict = Body(...)):
    pct = float(body.get("percent", 5.0))
    cohort = body.get("cohort", "canary")
    st = {"ts": time.time(), "cohort": cohort, "percent": pct, "status": "scheduled"}
    STATE.write_text(json.dumps(st, indent=2), encoding="utf-8")
    return {"ok": True, **st}

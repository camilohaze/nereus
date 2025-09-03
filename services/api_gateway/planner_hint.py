
from fastapi import APIRouter, HTTPException
import pathlib, json, time

router = APIRouter(prefix="/planner", tags=["planner-hint"])
HINT_P = pathlib.Path("data/runtime/planner_hint.json")

@router.get("/hint")
def get_hint():
    if not HINT_P.exists():
        raise HTTPException(status_code=404, detail="sin hint")
    j = json.loads(HINT_P.read_text(encoding="utf-8"))
    j["age_s"] = time.time() - float(j.get("ts", 0))
    return j

import os
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/ai", tags=["ai"])
AI_ENABLE_ACTIONS = os.getenv("AI_ENABLE_ACTIONS", "false").lower() in ("1","true","yes","on")

@router.post("/actions/execute")
def execute_action(payload: dict):
    if not AI_ENABLE_ACTIONS:
        # shadow mode: acknowledge but do not execute
        raise HTTPException(status_code=403, detail="AI actions disabled by feature flag")
# note: resolved
    return {"status":"accepted","action":payload.get("type","unknown")}

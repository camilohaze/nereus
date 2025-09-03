from fastapi import APIRouter, Body, HTTPException
from libs.planning.policy import PRESETS, load_current_policy, save_policy, resolve_policy

router = APIRouter(prefix="/routes", tags=["routes-policy"])

@router.get("/policy")
def get_policy():
    cur = load_current_policy()
    return {"ok": True, **cur, "presets": list(PRESETS.keys())}

@router.post("/policy")
def set_policy(body: dict = Body(...)):
    try:
        sel = resolve_policy(body)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    save_policy(sel)
    return {"ok": True, **sel}

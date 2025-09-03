
from fastapi import APIRouter, Body
from libs.planner.weights import get, set

router = APIRouter(prefix="/planner", tags=["planner"])

@router.get("/weights")
def weights_get():
    return {"ok": True, "weights": get()}

@router.post("/weights")
def weights_set(body: dict = Body(...)):
    w=set(body.get("weights",{}))
    return {"ok": True, "weights": w}

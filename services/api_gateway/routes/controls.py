from fastapi import APIRouter, Body
from pydantic import BaseModel
from typing import Dict
from apps.controller.mission_control import MissionController
from apps.navstack.planner import Planner

router = APIRouter(prefix="/control", tags=["control"])
planner = Planner()
controller = MissionController(planner)

class PlannerWeights(BaseModel):
    time_cost: float = 1.0
    energy_cost: float = 1.0
    risk_cost: float = 1.0
    wave_cost: float = 1.0

@router.post("/planner/weights")
def set_weights(w: PlannerWeights):
    planner.set_weights(w.model_dump())
    return {"ok": True, "weights": w.model_dump()}

class TestManeuverReq(BaseModel):
    yaw_rate: float = 5.0
    seconds: float = 3.0
    speed: float = 0.5

@router.post("/test-maneuver")
def test_maneuver(req: TestManeuverReq):
    controller.test_maneuver(req.yaw_rate, req.seconds, req.speed)
    return {"ok": True}

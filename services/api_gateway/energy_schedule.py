from fastapi import APIRouter, Body
from libs.mission.scheduler_energy import schedule_tasks
router = APIRouter(prefix="/energy", tags=["energy+"])
@router.post("/schedule_tasks")
def schedule(body: dict = Body(...)):
    tasks = body.get("tasks", [])
    soc_now = float(body.get("soc_now", 0.5))
    wh_forecast = float(body.get("wh_forecast", 800.0))
    return {"scheduled": schedule_tasks(tasks, soc_now, wh_forecast)}

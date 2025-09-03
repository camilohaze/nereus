
from fastapi import APIRouter, Body
import pathlib, json, time

RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
JOB_P = RUNTIME/"docking_job.json"
STATE_P = RUNTIME/"docking_state.json"

router = APIRouter(prefix="/docking", tags=["docking"])

@router.post("/start")
def start_job(body: dict = Body(...)):
    # body opcional: {target:{family,id,size_m}}
    JOB_P.write_text(json.dumps({"ts": time.time(), **body}, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True}

@router.post("/stop")
def stop_job():
    if JOB_P.exists(): JOB_P.unlink()
    return {"ok": True}

@router.get("/status")
def status():
    st = json.loads(STATE_P.read_text(encoding="utf-8")) if STATE_P.exists() else {"mode":"IDLE"}
    return st

from services.observability.selfcheck import snapshot as _self_snapshot

from fastapi import FastAPI, HTTPException, Depends, Header, Request
from typing import Dict, Optional, Tuple
import threading, uuid, json, os, time, httpx, hmac, hashlib, random, signal, shutil
from .metrics import router as metrics_router, JOBS as MET_JOBS
from .logging_setup import setup_logging
from .node import run as run_sim
log = setup_logging()
API_KEY = os.getenv("API_KEY")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET","")
WEBHOOK_TIMEOUT = int(os.getenv("WEBHOOK_TIMEOUT","5"))
WEBHOOK_RETRIES = int(os.getenv("WEBHOOK_RETRIES","2"))
MAX_JOBS = int(os.getenv("MAX_JOBS","3"))
ART_BASE = os.getenv("ARTIFACT_DIR","data/artifacts")
def require_api_key(x_api_key: str | None = Header(default=None)):
    if API_KEY and x_api_key != API_KEY: raise HTTPException(401, "invalid API key")
app = FastAPI(title="sim_orchestrator_ros2", version="3.1")
app.include_router(metrics_router)
JOBS: Dict[str, Dict] = {}
SEM = threading.Semaphore(max(1, MAX_JOBS))
SHUTTING_DOWN = False
def _sign(payload: bytes) -> str:
    if not WEBHOOK_SECRET: return ""
    return hmac.new(WEBHOOK_SECRET.encode("utf-8"), payload, hashlib.sha256).hexdigest()
def _notify_webhook(job_id: str, state: str, artifact_dir: str):
    if not WEBHOOK_URL: return
    body = json.dumps({"job_id": job_id, "state": state, "artifact_dir": artifact_dir}).encode("utf-8")
    sig = _sign(body); headers = {"X-Signature": sig} if sig else {}
    for i in range(WEBHOOK_RETRIES+1):
        try:
            to = WEBHOOK_TIMEOUT + i  # simple backoff
            with httpx.Client(timeout=to) as c: c.post(WEBHOOK_URL, content=body, headers=headers)
            return
        except Exception:
            time.sleep(0.5 + random.random()*0.5)
def _free_disk_ok(path: str) -> bool:
    try:
        total, used, free = shutil.disk_usage(path)
        return free > 100*1024*1024  # >100MB
    except Exception:
        return True
def _shutdown(*args):
    global SHUTTING_DOWN; SHUTTING_DOWN=True
    for j in JOBS.values():
        try: j["stop_event"].set()
        except: pass
for sig in (signal.SIGINT, signal.SIGTERM):
    try: signal.signal(sig, _shutdown)
    except: pass
@app.get("/health")
def health(*args, **kwargs):
    """Health unificado: delega a selfcheck.snapshot()"""
    try:
        return _self_snapshot()
    except Exception:
        return {"ok": False, "reason": "selfcheck_error"}

@app.post("/start")
def start(payload: Dict, request: Request, dep=Depends(require_api_key)):
    if SHUTTING_DOWN: raise HTTPException(503, "shutting down")
    job_id = payload.get("job_id") or uuid.uuid4().hex
    route = payload.get("route"); art_dir = payload.get("artifact_dir") or ART_BASE
    safety = payload.get("safety") or {}; ocean = payload.get("ocean") or {}; energy = payload.get("energy") or {}; sim = payload.get("sim") or {}
    if not route or not route.get("waypoints"): raise HTTPException(400, "route required")
    geofence_bbox: Optional[Tuple[float,float,float,float]] = None
    if "geofence_bbox" in safety: geofence_bbox = tuple(safety["geofence_bbox"])
    stop_event = threading.Event()
    SEM.acquire()
    rid = payload.get("request_id") or request.headers.get("X-Request-ID")
    JOBS[job_id] = {"state":"running","note":"", "stop_event": stop_event, "request_id": rid}
    MET_JOBS.set(len([1 for j in JOBS.values() if j['state']=='running']))
    def _worker():
        try:
            run_sim(job_id, route, art_dir, safety, ocean, energy, sim, stop_event, geofence_bbox)
            state = "canceled" if stop_event.is_set() else "succeeded"
            JOBS[job_id]["state"] = state; _notify_webhook(job_id, state, art_dir)
        except Exception as e:
            JOBS[job_id]["state"]="failed"; JOBS[job_id]["note"]=str(e); _notify_webhook(job_id, "failed", art_dir)
        finally:
            try: SEM.release()
            except: pass
            MET_JOBS.set(len([1 for j in JOBS.values() if j['state']=='running']))
    threading.Thread(target=_worker, daemon=True).start()
    log.info("ros2_job_started", extra={"job_id": job_id})
    return {"job_id": job_id}
@app.get("/status/{job_id}")
def status(job_id: str, dep=Depends(require_api_key)):
    st = JOBS.get(job_id)
    if not st: raise HTTPException(404, "job not found")
    return {"state": st["state"], "note": st.get("note",""), "request_id": st.get("request_id")}
@app.post("/cancel/{job_id}")
def cancel(job_id: str, dep=Depends(require_api_key)):
    st = JOBS.get(job_id)
    if not st: raise HTTPException(404, "job not found")
    st["stop_event"].set()
    return {"ok": True}



from fastapi.responses import JSONResponse

@app.get("/ready")
async def ready():
    return JSONResponse(content={"status": "ok"}, status_code=200)
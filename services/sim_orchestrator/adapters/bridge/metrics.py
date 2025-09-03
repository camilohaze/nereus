
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import APIRouter, Response, Request
REQS = Counter("bridge_requests_total","Total requests",["path","method","code"])
LAT  = Histogram("bridge_request_latency_seconds","Request latency",["path","method"])
JOBS_RUNNING = Gauge("bridge_jobs_running","Jobs running")
JOBS_QUEUED  = Gauge("bridge_jobs_queued","Jobs queued")
SIM_DURATION = Histogram("bridge_sim_duration_seconds","End-to-end simulation duration", buckets=(1,5,10,30,60,120,300,600,1200,3600,7200))
router = APIRouter()
@router.get("/metrics")
def metrics(): return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
def instrument(app):
    @app.middleware("http")
    async def _mw(request: Request, call_next):
        import time
        t0=time.time(); resp = await call_next(request)
        LAT.labels(request.url.path, request.method).observe(time.time()-t0)
        REQS.labels(request.url.path, request.method, str(resp.status_code)).inc()
        return resp


from prometheus_client import Gauge, Counter
bridge_queue_slots_available = Gauge("bridge_queue_slots_available","Slots libres en el semáforo de jobs")
jobs_started_total = Counter("jobs_started_total","Jobs iniciados")
jobs_canceled_total = Counter("jobs_canceled_total","Jobs cancelados")
artifacts_bytes_written_total = Counter("artifacts_bytes_written_total","Bytes escritos en artifacts")

def set_queue_slots_free(n: int):
    try: bridge_queue_slots_available.set(n)
    except Exception: pass

def inc_jobs_started(): 
    try: jobs_started_total.inc()
    except Exception: pass

def inc_jobs_canceled():
    try: jobs_canceled_total.inc()
    except Exception: pass

def add_artifacts_bytes(n: int):
    try: artifacts_bytes_written_total.inc(n)
    except Exception: pass

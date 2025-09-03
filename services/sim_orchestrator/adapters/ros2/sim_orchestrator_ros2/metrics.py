
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import APIRouter, Response
router = APIRouter()
REQS = Counter("ros2_requests_total","Total requests",["path","method","code"])
LAT  = Histogram("ros2_request_latency_seconds","Request latency",["path","method"])
JOBS = Gauge("ros2_jobs_running","Jobs running")
SIM_DURATION = Histogram("ros2_sim_duration_seconds","Simulation duration", buckets=(1,5,10,30,60,120,300,600,1200,3600,7200))
@router.get("/metrics")
def metrics(): return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

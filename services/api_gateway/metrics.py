
from fastapi import APIRouter, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, Gauge, generate_latest, REGISTRY

router = APIRouter(tags=["metrics"])

REQS = Counter("api_requests_total", "Total API requests", ["route", "method", "code"])

@router.middleware("http")
async def metrics_middleware(request: Request, call_next):
    response = await call_next(request)
    try:
        REQS.labels(route=request.url.path, method=request.method, code=str(response.status_code)).inc()
    except Exception:
        pass
    return response

@router.get("/metrics")
def metrics():
    return PlainTextResponse(generate_latest(REGISTRY), media_type="text/plain; version=0.0.4")

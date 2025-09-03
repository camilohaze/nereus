import os, json
from fastapi import APIRouter, HTTPException
from libs.logging.metrics import Counter
import httpx

router = APIRouter(prefix="/svc", tags=["services"])

REQS = Counter("svc_proxy_requests_total", "Service proxy requests", ["service"])

def _load_map() -> dict:
    # Allow JSON mapping via SVC_HEALTH_MAP, and per-service via SVC_HEALTH_URL__{NAME}
    m = {}
    j = os.environ.get("SVC_HEALTH_MAP", "")
    if j:
        try:
            m.update(json.loads(j))
        except Exception:
            pass
    for k, v in os.environ.items():
        if k.startswith("SVC_HEALTH_URL__"):
            name = k.split("__", 1)[1].lower()
            m[name] = v
    return m

@router.get("/{name}/health")
def svc_health(name: str):
    name = name.lower()
    REQS.labels(service=name).inc()
    mapping = _load_map()
    url = mapping.get(name)
    if not url:
        # Not configured → 503, explicit
        raise HTTPException(status_code=503, detail=f"service '{name}' not configured (set SVC_HEALTH_URL__{name.upper()})")
    try:
        r = httpx.get(url, timeout=2.0)
        # passthrough minimal payload
        try:
            payload = r.json()
        except Exception:
            payload = {"text": r.text[:400]}
        return {"status_code": r.status_code, "payload": payload}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"service '{name}' unreachable: {e}")

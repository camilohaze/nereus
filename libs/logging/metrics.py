"""Nereus lib module: libs/logging/metrics.py. Auto-added docstring to improve coverage."""
from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry, CONTENT_TYPE_LATEST, generate_latest
from time import time
from typing import Callable, Any
from functools import wraps

REGISTRY = CollectorRegistry(auto_describe=True)

REQ_COUNT = Counter("http_requests_total", "Total HTTP requests", ["service","method","path","code"], registry=REGISTRY)
REQ_LAT = Histogram("http_request_duration_seconds", "Request latency (s)", ["service","method","path"], registry=REGISTRY)
ERR_COUNT = Counter("errors_total", "Total errors", ["service","type"], registry=REGISTRY)

def instrument_fastapi(app, service_name: str):
    import time as _t
    from starlette.requests import Request
    from starlette.responses import Response

    @app.middleware("http")
    async def _metrics_mw(request: Request, call_next):
        start = _t.time()
        method = request.method
        path = request.url.path
        resp: Response
        try:
            resp = await call_next(request)
            return resp
        finally:
            dur = _t.time() - start
            code = getattr(resp, "status_code", 500)
            REQ_COUNT.labels(service_name, method, path, code).inc()
            REQ_LAT.labels(service_name, method, path).observe(dur)

def measure(service_name: str, op: str) -> Callable:
    def deco(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(*a, **k):
            start = time()
            try:
                return fn(*a, **k)
            except Exception as e:
                ERR_COUNT.labels(service_name, op).inc()
                raise
            finally:
                REQ_LAT.labels(service_name, "internal", op).observe(time()-start)
        return wrapper
    return deco

def metrics_app():
    # ASGI app for /metrics (if needed)
    from prometheus_client import make_asgi_app
    return make_asgi_app(REGISTRY)


# --- Lazy Gauge helpers ---
_GAUGES = {}

def get_gauge(name: str, doc: str = "gauge", labels: tuple = ()):
    if name in _GAUGES:
        return _GAUGES[name]
    try:
        g = Gauge(name, doc, labels, registry=REGISTRY) if labels else Gauge(name, doc, registry=REGISTRY)
    except ValueError:
        # Already registered by another worker
        g = REGISTRY._names_to_collectors.get(name)
    _GAUGES[name] = g
    return g

def set_gauge(name: str, value: float, doc: str = "gauge", labels: dict | None = None):
    if labels:
        g = get_gauge(name, doc, tuple(sorted(labels.keys())))
        g.labels(**labels).set(float(value))
    else:
        g = get_gauge(name, doc)
        g.set(float(value))
    return value

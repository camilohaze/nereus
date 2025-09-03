
import os, time, requests
from urllib.parse import urlparse, urljoin
from libs.observability.metrics import record_smoke

INTERVAL = float(os.getenv("CRON_SMOKE_INTERVAL_SEC", "300"))
TIMEOUT = float(os.getenv("SMOKE_TIMEOUT", "3.0"))
API = os.getenv("API_URL", "http://api_gateway:8000").rstrip("/") + "/"

def _ok(status): return (status < 500) or (status in (401,403,404))

def _internal_urls():
    for k, v in os.environ.items():
        if not k.endswith("_URL") or k in {"API_URL", "PLANNER_URL"}:
            continue
        try:
            u = urlparse(v)
        except Exception:
            continue
        if u.scheme not in {"http","https"}:
            continue
        if u.hostname and u.hostname != "api_gateway":
            yield k, v

def _gateway_prefixes():
    seen = set()
    for _, v in _internal_urls():
        try:
            from urllib.parse import urlparse
            host = urlparse(v).hostname
        except Exception:
            host = None
        if host:
            seen.add(host)
    seen.add("router_planner")
    return sorted(seen)

def run_once():
    sess = requests.Session()
    for key, url in _internal_urls():
        t0 = time.time(); ok = False
        try:
            r = sess.head(url, timeout=TIMEOUT)
            if not _ok(r.status_code):
                r = sess.get(url, timeout=TIMEOUT)
            ok = _ok(r.status_code)
        except Exception:
            ok = False
        dt = (time.time() - t0) * 1000.0
        record_smoke(f"int:{key}", ok, dt)

    base = API
    for p in _gateway_prefixes():
        url = urljoin(base, p + "/")
        t0 = time.time(); ok = False
        try:
            r = sess.head(url, timeout=TIMEOUT)
            if not _ok(r.status_code):
                r = sess.get(url, timeout=TIMEOUT)
            ok = _ok(r.status_code)
        except Exception:
            ok = False
        dt = (time.time() - t0) * 1000.0
        record_smoke(f"gw:{p}", ok, dt)

if __name__ == "__main__":
    while True:
        run_once()
        time.sleep(INTERVAL)

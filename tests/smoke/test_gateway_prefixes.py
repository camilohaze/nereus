import os
import re
import requests
from urllib.parse import urljoin

def _ok(status): return (status < 500) or (status in (401,403,404))

def _gateway():
    base = os.getenv("API_URL", "http://api_gateway:8000").rstrip("/") + "/"
    return base

def _candidate_prefixes():
    # Derivar desde variables *_URL internas: el host alias suele coincidir con el prefijo
    # e.g., sensorsd -> /sensorsd
    seen = set()
    for k, v in os.environ.items():
        if not k.endswith("_URL"):
            continue
        if k in {"API_URL"}:
            continue
        host = None
        try:
            from urllib.parse import urlparse
            host = urlparse(v).hostname
        except Exception:
            pass
        if not host or host == "api_gateway":
            continue
        # Prefijos válidos tipo router_planner, sensorsd, alerts, etc.
        seen.add(host)
    # Asegurar planner
    seen.add("router_planner")
    return sorted(seen)

def test_gateway_prefixes_reachable():
    base = _gateway()
    timeout = float(os.getenv("SMOKE_TIMEOUT", "3.0"))
    sess = requests.Session()
    bad = {}
    for p in _candidate_prefixes():
        url = urljoin(base, p + "/")
        try:
            r = sess.head(url, timeout=timeout)
            if not _ok(r.status_code):
                r = sess.get(url, timeout=timeout)
            assert _ok(r.status_code), f"{p} -> {r.status_code}"
        except Exception as e:
            bad[p] = str(e)
    if bad:
        raise AssertionError(f"Unreachable gateway prefixes: {bad}")

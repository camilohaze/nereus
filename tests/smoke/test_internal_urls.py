import os
import re
import time
import requests
from urllib.parse import urlparse

# Aceptamos como "alcanzable" cualquier status < 500 o 401/403 (auth requerida) o 404 (ruta base no existe pero host responde).
def _ok(status): return (status < 500) or (status in (401,403,404))

def _urls_from_env():
    for k, v in os.environ.items():
        if not k.endswith("_URL"):
            continue
        if k in {"API_URL", "PLANNER_URL"}:
            continue
        # Solo http/https
        try:
            u = urlparse(v)
        except Exception:
            continue
        if u.scheme not in {"http","https"}:
            continue
        # Consideramos internos los que NO apuntan a api_gateway
        if u.hostname and u.hostname != "api_gateway":
            yield k, v

def test_internal_hosts_reachable():
    timeout = float(os.getenv("SMOKE_TIMEOUT", "3.0"))
    session = requests.Session()
    errors = {}
    for key, url in _urls_from_env():
        # HEAD primero, si no soporta, GET
        try:
            r = session.head(url, timeout=timeout)
            if not _ok(r.status_code):
                r = session.get(url, timeout=timeout)
            assert _ok(r.status_code), f"{key} {url} -> {r.status_code}"
        except Exception as e:
            errors[key] = f"{url} :: {e}"
    if errors:
        raise AssertionError(f"Unreachable internal services: {errors}")

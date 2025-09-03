from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
import json, os, socket

DEFAULT_TIMEOUT = float(os.getenv("HTTP_TIMEOUT_SEC","2.0"))

def _get_json(url: str, headers: dict=None, timeout: float=DEFAULT_TIMEOUT):
    req = Request(url, headers=headers or {})
    try:
        with urlopen(req, timeout=timeout) as r:
            ctype = r.headers.get("Content-Type","")
            data = r.read().decode("utf-8","ignore")
            if "application/json" in ctype or data.strip().startswith("{") or data.strip().startswith("["):
                return json.loads(data)
            return {"raw": data}
    except (URLError, HTTPError, socket.timeout):
        return None

def energyd_status():
    url = os.getenv("ENERGYD_URL")  # e.g. http://energyd:8080/health
    if not url:
        return None
    return _get_json(url)

def healthd_status():
    url = os.getenv("HEALTHD_URL")
    if not url:
        return None
    return _get_json(url)

def navstack_status():
    url = os.getenv("NAVD_URL")
    if not url:
        return None
    return _get_json(url)

def autopilot_status():
    url = os.getenv("AUTOPILOT_URL")
    if not url:
        return None
    return _get_json(url)

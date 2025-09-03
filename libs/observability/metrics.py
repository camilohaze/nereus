
import os, time, json
from typing import Optional
try:
    import requests
except Exception:
    requests = None

_NS = os.getenv("OBS_NAMESPACE", "nereus")
_JOB = os.getenv("OBS_JOB", "smokes")

def record_smoke(prefix: str, ok: bool, latency_ms: float, extra: Optional[dict]=None) -> None:
    payload = {
        "ts": int(time.time() * 1000),
        "ns": _NS,
        "job": _JOB,
        "prefix": prefix,
        "ok": 1 if ok else 0,
        "latency_ms": float(latency_ms),
        "extra": extra or {},
    }
    print("[obs.smoke]", json.dumps(payload, ensure_ascii=False))

    pgw = os.getenv("PROMETHEUS_PUSHGATEWAY_URL")
    if requests and pgw:
        try:
            labels = f'ns="{_NS}",job="{_JOB}",prefix="{prefix}"'
            body = ""
            body += f'nereus_smoke_ok{{{labels}}} {1 if ok else 0}\n'
            body += f'nereus_smoke_latency_ms{{{labels}}} {latency_ms:.3f}\n'
            instance = os.getenv("OBS_INSTANCE", "local")
            url = f"{pgw.rstrip('/')}/metrics/job/{_JOB}/instance/{instance}"
            requests.post(url, data=body.encode("utf-8"), timeout=3)
        except Exception:
            pass

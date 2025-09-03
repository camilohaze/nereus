APP_LAZY = globals().get('app', None)

import json
from services.observability.dashboard import integrity_dashboard
from services.observability.key_health import key_health
from .security import load_security

# Endpoint lógico interno: requiere token válido y pasa por rate-limit
def get_observability_snapshot(ip:str, route:str, token:str)->tuple[int, str]:
    jwt, rl = load_security()
    if not rl.allow(ip, route):
        return 429, json.dumps({"error":"rate_limited"})
    ver = jwt.verify(token or "")
    if not ver.get("ok", False):
        return 401, json.dumps({"error":"unauthorized"})
    data = integrity_dashboard()
    data["key_health"] = key_health()
    return 200, json.dumps(data, ensure_ascii=False)



from services.observability import selfcheck as _sc

def get_selfcheck_snapshot(ip:str, route:str, token:str):
    jwt, rl = load_security()
    if not rl.allow(ip, route):
        return 429, json.dumps({"error":"rate_limited"})
    ver = jwt.verify(token or "")
    if not ver.get("ok", False):
        return 401, json.dumps({"error":"unauthorized"})
    data = _sc.snapshot()
    return 200, json.dumps(data, ensure_ascii=False)



import yaml, os, json
from services.observability.correlation import correlate
from services.observability.timestamper import stamp_manifest_signature
from .security import load_security

def _internal_enabled(key:str)->bool:
    try:
        cfg = yaml.safe_load(open("data/configs/api_internal.yaml","r",encoding="utf-8"))
        return bool(cfg.get("observability",{}).get(key, False))
    except Exception:
        return False

def get_secops_snapshot(ip:str, route:str, token:str):
    if not _internal_enabled("enable_secops"):
        return 404, json.dumps({"error":"not_enabled"})
    jwt, rl = load_security()
    if not rl.allow(ip, route):
        return 429, json.dumps({"error":"rate_limited"})
    ver = jwt.verify(token or "")
    if not ver.get("ok", False):
        return 401, json.dumps({"error":"unauthorized"})
    # correlación básica (usa baseline actual contra sí mismo si no hay previo)
    last_m = "data/integrity/last_manifest.json"
    prev_m = "data/integrity/last_manifest.json"
    corr = correlate("data/alerts/log.jsonl", last_manifest=last_m, prev_manifest=prev_m)
    # opcional: crear/encadenar sello temporal del manifest actual
    ts = stamp_manifest_signature()
    body = {"correlation": corr, "timestamp": ts}
    return 200, json.dumps(body, ensure_ascii=False)

# OTA internal endpoints (opcionales)
def get_ota_status(ip:str, route:str, token:str):
    try:
        import yaml
        from .security import load_security
        from services.ota.manager import OTAManager
        cfg = yaml.safe_load(open("data/configs/api_internal.yaml","r",encoding="utf-8"))
        if not cfg.get("observability",{}).get("enable_ota", True):
            return 404, '{"error":"not_enabled"}'
        jwt, rl = load_security()
        if not rl.allow(ip, route): return 429, '{"error":"rate_limited"}'
        if not jwt.verify(token or "").get("ok", False): return 401, '{"error":"unauthorized"}'
        mgr = OTAManager()
        return 200, json.dumps(mgr.status())
    except Exception:
        return 500, '{"error":"internal"}'

def post_ota_activate(ip:str, route:str, token:str, bank:str):
    try:
        import yaml
        from .security import load_security
        from services.ota.manager import OTAManager
        cfg = yaml.safe_load(open("data/configs/api_internal.yaml","r",encoding="utf-8"))
        if not cfg.get("observability",{}).get("enable_ota", True):
            return 404, '{"error":"not_enabled"}'
        jwt, rl = load_security()
        if not rl.allow(ip, route): return 429, '{"error":"rate_limited"}'
        if not jwt.verify(token or "").get("ok", False): return 401, '{"error":"unauthorized"}'
        mgr = OTAManager()
        r = mgr.activate(bank)
        return 200 if r.get("ok") else 400, json.dumps(r)
    except Exception:
        return 500, '{"error":"internal"}'

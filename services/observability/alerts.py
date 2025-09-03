
import json, time, yaml, os
from .key_health import key_health
from .telemetry_sign import sign

CFG = "data/configs/alerts.yaml"
STATE = "data/alerts/.state_key_health.json"

def _load_state():
    if os.path.exists(STATE):
        try: return json.load(open(STATE,"r",encoding="utf-8"))
        except Exception: return {}
    return {}

def _save_state(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE,"w",encoding="utf-8"), indent=2, ensure_ascii=False)

def maybe_emit_key_health(now=None):
    cfg = yaml.safe_load(open(CFG,"r",encoding="utf-8"))
    if not cfg.get("enabled", True): 
        return None
    st = _load_state()
    now = int(now or time.time())
    throttle = int(cfg.get("key_health",{}).get("throttle_s", 300))
    last = int(st.get("last_ts", 0))
    if (now - last) < throttle:
        return None
    h = key_health(now=now)
    want = cfg.get("key_health",{}).get("min_status","WARN")
    status_order = {"OK":0,"WARN":1,"CRIT":2}
    if status_order.get(h["status"],0) >= status_order.get(want,1):
        env = sign(cfg.get("key_health",{}).get("topic","observability/key_health"),
                   json.dumps(h, ensure_ascii=False).encode(),
                   now=now)
        st["last_ts"] = now
        _save_state(st)
        return env
    return None

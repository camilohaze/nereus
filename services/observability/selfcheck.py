
from pathlib import Path
import yaml as _yaml
def _load_sentinel_cfg():
    base = Path(__file__).resolve().parents[2]
    try:
        cfg = _yaml.safe_load(open(str(base/"data/configs/sentinel.yaml"),"r",encoding="utf-8")) or {}
    except Exception:
        cfg = {}
    thr = (cfg.get("thresholds") or {})
    sm  = (cfg.get("status_map") or {"ok":0,"degraded":1,"crit":2})
    return thr, sm
STATUS_CODE_MAP={'ok':0,'degraded':1,'crit':2}

# [AUTO] defaults for snapshot
def _ensure_defaults(d: dict) -> dict:
    d = d or {}
    d.setdefault("ok", True)
    d.setdefault("energy", {"soc_pct": 100.0})
    d.setdefault("comms", {"link_rtt_ms": 0})
    d.setdefault("sea", {"cap": d.get("sea_speed_cap", 99.0)})
    return d


# [AUTO] Sentinel hook (opcional)
try:
    from services.observability import sentinel as _sentinel
except Exception:
    _sentinel = None


import time

_REG = {}

def register(name:str, func):
    _REG[name] = func

def snapshot()->dict:
    out = {}
    for k,f in _REG.items():
        try:
            out[k] = f()
        except Exception as e:
            out[k] = {"ok": False, "error": str(e)}
    out["_ts"] = int(time.time())
    return out

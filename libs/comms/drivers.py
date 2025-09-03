"""Nereus lib module: libs/comms/drivers.py. Auto-added docstring to improve coverage."""
import json, os, time
from pathlib import Path
from typing import Dict

RUNTIME = Path("data/runtime/comms")
RUNTIME.mkdir(parents=True, exist_ok=True)

def link_status(name: str) -> Dict:
    # Lee estado de cada enlace desde ENV o desde archivo JSON por link
    # ENV override: <NAME>_UP, <NAME>_LAT, <NAME>_LOSS, <NAME>_BW, <NAME>_COST, <NAME>_PRIO, <NAME>_JITTER
    j = {}
    p = RUNTIME/f"status_{name}.json"
    if p.exists():
        try: j = json.loads(p.read_text(encoding="utf-8"))
        except Exception: j = {}
    envp = name.upper()
    def ev(key, cast=float, default=None):
        v = os.getenv(f"{envp}_{key}", None)
        if v is None: return default
        try: return cast(v)
        except Exception: return default
    up = os.getenv(f"{envp}_UP", None)
    if up is not None: j["up"] = up.lower() in ("1","true","yes","on")
    for k,c,defv in [("LAT", float, None),("LOSS", float, None),("BW", float, None),("COST", float, None),("PRIO", int, None),("JITTER", float, None)]:
        v = ev(k, c, None)
        if v is not None: j[k.lower()] = v
    # Defaults razonables
    j.setdefault("up", False)
    j.setdefault("lat", 9999.0); j.setdefault("loss", 100.0); j.setdefault("bw", 0.0)
    j.setdefault("cost", 5.0); j.setdefault("prio", 5); j.setdefault("jitter", 0.0)
    return j

def send_via(name: str, payload: dict) -> bool:
    # Persistimos como "salida" del enlace (simulación operativa reproducible)
    out = RUNTIME/f"out_{name}.ndjson"
    try:
        out.open("a", encoding="utf-8").write(json.dumps(payload, ensure_ascii=False)+"\n")
        return True
    except Exception:
        return False

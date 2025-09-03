from __future__ import annotations

from typing import Dict, Any
from libs.planning.policy import PRESETS, load_current_policy

def decide_policy(evt: Dict[str, Any]) -> Dict[str, Any]:
    t = str(evt.get("type","")).lower()
    lvl = str(evt.get("level","")).lower()
    # Sea state
    if t in ("sea_state","metocean"):
        try:
            swh = float(evt.get("swh", 0.0))
        except Exception:
            swh = 0.0
        if swh >= 3.5:
            return {"policy":"storm", **PRESETS["storm"]}
    # Energy
    if t == "energy":
        try:
            soc = float(evt.get("soc", 100.0))
        except Exception:
            soc = 100.0
        if soc <= 15.0:
            return {"policy":"emergency", **PRESETS["emergency"]}
        if soc <= 30.0:
            return {"policy":"eco", **PRESETS["eco"]}
    # Links
    if t in ("link","comms"):
        try:
            links = int(evt.get("links", 1))
        except Exception:
            links = 1
        if links <= 0 or lvl in ("critical","alert"):
            return {"policy":"safe", **PRESETS["safe"]}
    # Default: keep current
    cur = load_current_policy()
    return {"policy": cur.get("policy","balanced"), **cur}

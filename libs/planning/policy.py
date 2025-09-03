from __future__ import annotations

from pathlib import Path
import json
from typing import Dict, Any

PRESETS = {
    "balanced": {"weights": {"risk": 0.5, "energy": 0.3, "distance": 0.2}, "swh_weight": 0.25},
    "eco":      {"weights": {"risk": 0.4, "energy": 0.5, "distance": 0.1}, "swh_weight": 0.20},
    "fast":     {"weights": {"risk": 0.4, "energy": 0.1, "distance": 0.5}, "swh_weight": 0.15},
    "safe":     {"weights": {"risk": 0.7, "energy": 0.2, "distance": 0.1}, "swh_weight": 0.35},
    "storm":    {"weights": {"risk": 0.8, "energy": 0.1, "distance": 0.1}, "swh_weight": 0.50, "limits": {"risk_max": 0.30, "swh_max": 3.5}},
    "survey":   {"weights": {"risk": 0.2, "energy": 0.5, "distance": 0.3}, "swh_weight": 0.20},
    "emergency":{"weights": {"risk": 0.5, "energy": 0.1, "distance": 0.4}, "swh_weight": 0.35, "limits": {"risk_max": 0.35}},
}

POLICY_P = Path("data/configs/routes_policy.json")

def load_current_policy() -> Dict[str, Any]:
    if POLICY_P.exists():
        try:
            return json.loads(POLICY_P.read_text(encoding="utf-8"))
        except Exception:
            pass
    # default
    return {"policy": "balanced", **PRESETS["balanced"]}

def save_policy(sel: Dict[str, Any]) -> None:
    POLICY_P.parent.mkdir(parents=True, exist_ok=True)
    POLICY_P.write_text(json.dumps(sel, ensure_ascii=False), encoding="utf-8")

def resolve_policy(name_or_weights: Dict[str, Any]) -> Dict[str, Any]:
    if "policy" in name_or_weights:
        name = str(name_or_weights["policy"])
        if name not in PRESETS:
            raise ValueError("invalid_preset")
        return {"policy": name, **PRESETS[name]}
    if "weights" in name_or_weights:
        w = name_or_weights.get("weights") or {}
        swh_w = float(name_or_weights.get("swh_weight", 0.25))
        # normalize weights sum to 1
        r = float(w.get("risk", 0.0))
        e = float(w.get("energy", 0.0))
        d = float(w.get("distance", 0.0))
        total = (r+e+d) or 1.0
        w_norm = {"risk": r/total, "energy": e/total, "distance": d/total}
        lim = name_or_weights.get("limits", {}) or {}
        lim_sanitized = {}
        if "risk_max" in lim:
            try: lim_sanitized["risk_max"] = float(lim["risk_max"])
            except Exception: pass
        if "swh_max" in lim:
            try: lim_sanitized["swh_max"] = float(lim["swh_max"])
            except Exception: pass
        out = {"policy": "custom", "weights": w_norm, "swh_weight": swh_w}
        if lim_sanitized:
            out["limits"] = lim_sanitized
        return out
    raise ValueError("invalid_payload")

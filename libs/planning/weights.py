"""Nereus lib module: libs/planner/weights.py. Auto-added docstring to improve coverage."""

import json, pathlib
P = pathlib.Path("data/configs/planner_weights.json")
P.parent.mkdir(parents=True, exist_ok=True)

DEFAULT = {"time":1.0,"energy":1.0,"risk":1.0,"no_go":1.2,"waves":1.0,"currents":1.0}

def get()->dict:
    if P.exists():
        try: return json.loads(P.read_text(encoding='utf-8'))
        except Exception: return DEFAULT.copy()
    return DEFAULT.copy()

def set(weights:dict)->dict:
    w = get(); w.update({k: float(v) for k,v in weights.items()})
    P.write_text(json.dumps(w, indent=2), encoding='utf-8')
    return w

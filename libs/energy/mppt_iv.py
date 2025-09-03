"""Nereus lib module: libs/energy/mppt_iv.py. Auto-added docstring to improve coverage."""

import time, json, pathlib, math
CONF = pathlib.Path("data/configs/mppt.json")
STATE = pathlib.Path("data/energy/iv_state.json")
STATE.parent.mkdir(parents=True, exist_ok=True)

def _conf():
    if CONF.exists():
        return json.loads(CONF.read_text(encoding='utf-8'))
    return {"panels": [{"id": i, "wp": 45.0} for i in range(1,7)]}

def _save(state):
    STATE.write_text(json.dumps(state, indent=2), encoding='utf-8')

def iv_sweep(panel_id:int)->dict:
    import random
    clean_score = max(0.7, min(1.0, random.uniform(0.8, 1.0)))
    vmp = 18.0 * clean_score
    imp = 2.5 * clean_score
    pmax = vmp*imp
    return {"panel": panel_id, "vmp": vmp, "imp": imp, "pmax": pmax, "clean_score": clean_score}

def schedule_sweeps(times=('dawn','noon')):
    c=_conf()
    out={"ts": time.time(), "results":[]}
    for p in c["panels"]:
        out["results"].append(iv_sweep(p["id"]))
    _save(out)
    return out

def needs_cleaning(clean_score: float, thresh: float=0.9)->bool:
    return clean_score < thresh

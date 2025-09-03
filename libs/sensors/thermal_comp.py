from __future__ import annotations

"""Nereus lib module: libs/sensors/thermal_comp.py. Auto-added docstring to improve coverage."""

import json, pathlib

CAL = pathlib.Path('data/calibrations/thermal_comp.json')

def _load():
    if CAL.exists():
        try: return json.loads(CAL.read_text(encoding='utf-8'))
        except Exception: return {}
    return {}

def update(model: str, temp_c: float, bias_vec):
    j = _load()
    arr = j.get(model) or []
    arr.append({'t': float(temp_c), 'bias': list(map(float, bias_vec))})
    if len(arr) > 200: arr = arr[-200:]
    j[model] = arr
    CAL.parent.mkdir(parents=True, exist_ok=True)
    CAL.write_text(json.dumps(j, indent=2), encoding='utf-8')

def estimate(model: str, temp_c: float):
    j = _load(); arr = j.get(model) or []
    if not arr: return (0.0,0.0,0.0)
    # promedio de las 10 muestras más cercanas en T
    arr2 = sorted(arr, key=lambda x: abs(x['t']-temp_c))[:10]
    bx = sum(a['bias'][0] for a in arr2)/len(arr2)
    by = sum(a['bias'][1] for a in arr2)/len(arr2)
    bz = sum(a['bias'][2] for a in arr2)/len(arr2)
    return (bx,by,bz)

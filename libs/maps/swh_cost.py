from __future__ import annotations

"""Nereus lib module: libs/maps/swh_cost.py. Auto-added docstring to improve coverage."""

import pathlib, json, yaml

CFG = pathlib.Path('data/configs/planner_costs.yaml')
OCEAN = pathlib.Path('data/runtime/ocean_state.json')   # si no hay grid, usa SWH global
GRID = pathlib.Path('data/maps/sea_swh_grid.json')      # opcional: FeatureCollection con {swh}

def _cfg():
    y = yaml.safe_load(CFG.read_text(encoding='utf-8')) if CFG.exists() else {}
    w = (y.get('weights') or {}); th=(y.get('swh_thresholds') or {}); pen=(y.get('penalties') or {})
    return w, th, pen

def _swh_global():
    if not OCEAN.exists(): return None
    try: return float(json.loads(OCEAN.read_text(encoding='utf-8')).get('swh_m'))
    except Exception: return None

def _swh_from_grid(lat: float, lon: float):
    if not GRID.exists(): return None
    try:
        js = json.loads(GRID.read_text(encoding='utf-8'))
        # simplificado: escoger la celda más cercana (prop coords [lon,lat])
        best=None; bd=1e9
        for f in js.get('features',[]):
            g=f.get('geometry',{}); p=f.get('properties',{})
            if g.get('type')=='Point':
                LON,LAT = g.get('coordinates',[None,None])[:2]
                if LAT is None or LON is None: continue
                d=(LAT-lat)**2+(LON-lon)**2
                if d<bd: bd=d; best=p.get('swh')
        return float(best) if best is not None else None
    except Exception:
        return None

def swh_penalty(lat: float, lon: float)->float:
    w, th, pen = _cfg()
    swh = _swh_from_grid(lat, lon)
    if swh is None: swh = _swh_global()
    if swh is None: return 0.0
    if swh >= float(th.get('rough',2.5)): return float(pen.get('rough',0.25))
    if swh >= float(th.get('moderate',1.8)): return float(pen.get('moderate',0.12))
    if swh >= float(th.get('mild',1.2)): return float(pen.get('mild',0.05))
    return 0.0

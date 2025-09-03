from __future__ import annotations

"""Nereus lib module: libs/risk/detectability.py. Auto-added docstring to improve coverage."""

import pathlib, yaml, json, math, time

CFG  = pathlib.Path('data/configs/detectability.yaml')
SEA  = pathlib.Path('data/runtime/ocean_state.json')
ROUTE= pathlib.Path('data/runtime/current_route.geojson')

def _load_cfg():
    y = yaml.safe_load(CFG.read_text(encoding='utf-8')) if CFG.exists() else {}
    return (y.get('weights') or {}), (y.get('params') or {})

def _swh():
    try:
        j = json.loads(SEA.read_text(encoding='utf-8'))
        return float(j.get('swh_m')) if j and j.get('swh_m') is not None else None
    except Exception:
        return None

def _clamp(x,a=0.0,b=1.0): return max(a, min(b, x))

def score_point(context: dict | None = None)->dict:
    w, p = _load_cfg()
    c = dict(p); 
    if context: c.update(context)
    # Derivados
    tod = c.get('time_of_day','auto')
    if tod=='auto':
        # heurístico: noche 20-06 local → requiere que el caller ponga esto si lo sabe
        h = int(time.gmtime().tm_hour)  # fallback UTC (caller debería fijarlo)
        tod = 'night' if (h<6 or h>=20) else 'day'
    swh = c.get('sea_state_swh_m')
    if swh is None:
        swh = _swh()
    swh = 0.0 if swh is None else float(swh)
    # Componentes 0..1
    visual = 0.6 if tod=='day' else 0.35
    if c.get('paint_low_vis', False):
        visual *= 0.9
    if tod=='night' and c.get('nav_lights_on', True):
        visual *= 1.15
    # Radar: más clutter con swh alto reduce detectabilidad
    radar = 0.65
    radar *= (0.85 if swh>=1.8 else (0.93 if swh>=1.2 else 1.0))
    if c.get('radar_reflector_on', True):
        radar *= 0.6   # reflector pasivo bien colocado reduce detectabilidad deseada? al revés: aumenta visibilidad. Aquí interpretamos score como "prob. de ser detectado"; reflector ON => sube score.
    # Corregimos: si reflector ON, aumentar score
    if c.get('radar_reflector_on', True):
        radar = min(1.0, radar * (1.0/0.6))  # revertir reducción -> +66%
    # Thermal/IR
    thermal = 0.35
    if c.get('cam_hotspots', False):
        thermal *= 1.15
    # Acoustic
    acoustic = 0.25
    if c.get('cavitation_risk', False):
        acoustic *= 1.4
    # RF
    rf = 0.0
    if c.get('ais_tx', False):
        rf += 1.0
    rf += _clamp( c.get('lte_duty',0.2)*0.7 + c.get('iridium_duty',0.05)*0.9, 0, 1)
    # Escala por densidad AIS/entorno
    dens = _clamp(c.get('ais_density',0.3),0,1)
    # Ponderación
    ws = dict(
        visual = float(w.get('visual_day' if tod=='day' else 'visual_night', 0.2)),
        radar  = float(w.get('radar',0.25)),
        thermal= float(w.get('thermal',0.1)),
        acoustic=float(w.get('acoustic',0.1)),
        rf     = float(w.get('rf',0.15)),
    )
    comp = dict(visual=visual, radar=radar, thermal=thermal, acoustic=acoustic, rf=rf)
    base = sum(comp[k]*ws[k] for k in ws.keys()) / max(1e-6, sum(ws.values()))
    # Densidad multiplica (más observadores → más prob. de ser detectado)
    total = _clamp(base * (0.6 + 0.8*dens), 0, 1)
    return {"score": total, "components": comp, "weights": ws, "context": {"tod": tod, "swh": swh, "ais_density": dens}}

def score_route(points: list[list[float]]|None=None)->dict:
    if points is None and ROUTE.exists():
        try:
            g = json.loads(ROUTE.read_text(encoding='utf-8'))
            coords = g.get('features',[{}])[0].get('geometry',{}).get('coordinates',[])
            # coords lon,lat -> lat,lon
            points = [[c[1],c[0]] for c in coords]
        except Exception:
            points = None
    if not points:
        return {"avg": None, "max": None, "n": 0}
    vals=[]
    for lat,lon in points:
        s = score_point().get('score',0.0)  # simple: mismo contexto global; si hay grid de densidad RF/AIS se podría muestrear
        vals.append(s)
    return {"avg": sum(vals)/len(vals), "max": max(vals), "n": len(vals)}

from __future__ import annotations

"""Nereus lib module: libs/ml/prop_guard.py. Auto-added docstring to improve coverage."""

import pathlib, json, math, time

# Simplificación: heurística con dos fuentes -> vibración (IMU) y probabilidades de 'debris' en visión (Coral)
VIB = pathlib.Path('logs/vibration.ndjson')
VIS = pathlib.Path('logs/vision.ndjson')
OUT = pathlib.Path('data/runtime/prop_guard.json')

def _tail(path: pathlib.Path, n=100):
    if not path.exists(): return []
    lines = path.read_text(encoding='utf-8').splitlines()
    return lines[-n:]

def score():
    # VIB: calcular RMS de las últimas muestras (eje Z) y normalizar
    vib = _tail(VIB, 200)
    vib_rms = 0.0
    if vib:
        vals = []
        for ln in vib:
            try:
                j = json.loads(ln); vals.append(abs(float(j.get('az',0.0))))
            except Exception: pass
        if vals:
            vib_rms = (sum(v*v for v in vals)/len(vals))**0.5
    vib_s = min(1.0, vib_rms/0.5)  # normalización simple

    # VIS: usar probabilidad promedio de 'debris/rope' de las últimas detecciones
    vis = _tail(VIS, 50)
    p_vis = 0.0; c=0
    for ln in vis:
        try:
            j = json.loads(ln)
            p = float(j.get('p_debris',0.0))
            p_vis += p; c+=1
        except Exception: pass
    p_vis = (p_vis/c) if c else 0.0

    s = 0.6*vib_s + 0.4*p_vis
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({'score': s, 'ts': time.time()}), encoding='utf-8')
    return s

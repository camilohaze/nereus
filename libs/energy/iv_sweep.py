from dataclasses import dataclass
from typing import List, Tuple
import time

@dataclass
class IVPoint:
    voltage: float
    current: float

@dataclass
class SweepResult:
    panel_id: str
    points: List[IVPoint]
    v_mpp: float
    i_mpp: float
    p_mpp: float
    diag_score: float  # 1.0 ideal, <0.8 sucio/degradado

def sweep_panel(measure_fn, setpoint_fn, panel_id: str, v_range: Tuple[float,float], steps: int = 20, dwell: float = 0.08) -> SweepResult:
    """
    Barrido IV real: setea tensión (setpoint_fn) y mide corriente (measure_fn).
    Devuelve MPP y un score de diagnóstico simple.
    """
    vmin, vmax = v_range
    points = []
    for i in range(steps + 1):
        v = vmin + (vmax - vmin) * i / steps
        setpoint_fn(panel_id, v)
        time.sleep(dwell)
        V, I = measure_fn(panel_id)
        points.append(IVPoint(voltage=V, current=I))
    mpp = max(points, key=lambda p: p.voltage * p.current)
    p_nominal = vmax * points[0].current if points else 1.0
    diag = 1.0 if p_nominal <= 0 else max(0.0, min(1.1, (mpp.voltage * mpp.current) / (p_nominal)))
    return SweepResult(panel_id=panel_id, points=points, v_mpp=mpp.voltage, i_mpp=mpp.current, p_mpp=mpp.voltage*mpp.current, diag_score=diag)



import numpy as np

def analyze(v, i):
    """Analiza barrido I-V y devuelve Voc, Isc, Vmp, Imp, Pmax, FF."""
    v = np.asarray(v, dtype=float).ravel()
    i = np.asarray(i, dtype=float).ravel()
    if v.size != i.size or v.size < 2:
        raise ValueError("Vectores V e I inválidos")
    # Ordenar por voltaje
    idx = np.argsort(v)
    v = v[idx]; i = i[idx]
    p = v*i
    k = int(np.argmax(p))
    Vmp, Imp, Pmax = float(v[k]), float(i[k]), float(p[k])
    Isc = float(i[v<=0.0].max() if np.any(v<=0.0) else i[0])
    Voc = float(np.interp(0.0, i[::-1], v[::-1])) if (np.min(i)<=0<=np.max(i)) else float(v[-1])
    FF = float((Vmp*Imp)/(Voc*Isc)) if Voc>0 and Isc>0 else 0.0
    return {"Voc":Voc,"Isc":Isc,"Vmp":Vmp,"Imp":Imp,"Pmax":Pmax,"FF":FF}

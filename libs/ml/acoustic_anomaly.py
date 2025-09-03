from __future__ import annotations

"""Nereus lib module: libs/ml/acoustic_anomaly.py. Auto-added docstring to improve coverage."""

import math
def _energy(x:list[float])->float: return sum(v*v for v in x)/max(1,len(x))
def _zcr(x:list[float])->float:
    z=0
    for a,b in zip(x[:-1], x[1:]):
        if (a>=0 and b<0) or (a<0 and b>=0): z+=1
    return z/float(max(1,len(x)-1))
def _spectral_centroid(x:list[float])->float:
    # DFT mínima (10 bins) para evitar numpy
    N=len(x); B=10
    cent=0.0; total=0.0
    for k in range(1,B+1):
        re=0.0; im=0.0
        for n,v in enumerate(x):
            ang=2*math.pi*k*n/N
            re+=v*math.cos(ang); im-=v*math.sin(ang)
        mag=re*re+im*im
        cent += k*mag; total += mag
    return (cent/total)/B if total>0 else 0.0
def score(x:list[float])->float:
    e=_energy(x); z=_zcr(x); c=_spectral_centroid(x)
    # referencia nominal (tono limpio moderado)
    e0, z0, c0 = 0.3, 0.1, 0.2
    de = max(0.0, (e-e0)/max(0.1,e0))
    dz = max(0.0, (z-z0)/max(0.05,z0))
    dc = max(0.0, (c-c0)/max(0.05,c0))
    raw = 0.5*de + 0.3*dz + 0.2*dc
    return float(1.0 - math.exp(-raw))

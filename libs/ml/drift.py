from __future__ import annotations

import math

def _bins(values, nbins=10):
    if not values: return [0]*nbins
    vmin, vmax = min(values), max(values)
    if vmin==vmax:
        arr = [0]*nbins; arr[-1] = len(values); return arr
    width = (vmax-vmin)/nbins
    hist = [0]*nbins
    for v in values:
        idx = min(int((v - vmin)/width), nbins-1)
        hist[idx]+=1
    return hist

def population_stability_index(expected: list[float], actual: list[float], nbins=10) -> float:
    e = _bins(expected, nbins); a = _bins(actual, nbins)
    total_e = sum(e) or 1; total_a = sum(a) or 1
    psi = 0.0
    for ei, ai in zip(e, a):
        pe = max(ei/total_e, 1e-12); pa = max(ai/total_a, 1e-12)
        psi += (pa - pe) * math.log(pa/pe)
    return psi

def drift_status(expected: list[float], actual: list[float], nbins=10) -> dict:
    psi = population_stability_index(expected, actual, nbins)
    level = "low"
    if psi>0.25: level = "high"
    elif psi>0.1: level = "medium"
    return {"psi": round(psi,4), "level": level}

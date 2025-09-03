"""Nereus lib module: libs/energy/mppt/sombra_v2.py. Auto-added docstring to improve coverage."""

from typing import List, Tuple, Dict
def track(iv: List[Tuple[float,float]], temp_c: float|None=None)->Dict[str,float]:
    if not iv: return {"v":0.0,"i":0.0,"p":0.0,"shade":False}
    iv_sorted = sorted(iv, key=lambda x:x[0])
    best_v,best_i,best_p=0.0,0.0,-1.0
    for v,i in iv_sorted:
        p=v*i
        if p>best_p: best_v,best_i,best_p=v,i,p
    if temp_c is not None:
        coef = 1.0 + (-0.003)*(temp_c-25.0)
        best_v *= coef; best_p = best_v*best_i
    return {"v":float(best_v),"i":float(best_i),"p":float(best_p),"shade":False}

"""Nereus lib module: libs/mission/planner.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
from typing import List, Tuple
from libs.utils.units import route_nm
@dataclass
class PlanResult: nm: float; hours: float; safety: float; eff_kn: float
class Planner:
    def __init__(self, cruise_kn: float=3.0, daylight: float=0.6):
        self.cruise_kn=max(0.5,min(6.0,cruise_kn)); self.daylight=max(0,min(1,daylight))
    def plan(self, coords: List[Tuple[float,float]], sea_state:int=2)->PlanResult:
        nm = route_nm(coords); penalty = 1.0 - max(0,min(6,sea_state))*0.06
        eff = max(0.5, self.cruise_kn*penalty); hours = nm/eff if eff>0 else float('inf')
        safety = max(0.0,min(1.0, 0.7*penalty+0.3*self.daylight))
        return (PlanResult(nm, hours, safety, eff))
    def alternatives(self, coords: List[Tuple[float,float]], n:int=5)->List[PlanResult]:
        L=len(coords); outs=[]
        for f in [0.85,0.9,1.0,1.1,1.15][:max(1,min(5,n))]:
            idx=max(2,min(L,int(L*f))); outs.append(self.plan(coords[:idx]))
        return sorted(outs,key=lambda r:r.nm)


# Hook de coste ambiental por tramo dentro de evaluate() ya pondera distancia/oleaje/corriente.
# Aquí ajustamos la velocidad efectiva a partir del penalizador ambiental agregado.
def env_penalty_for_path(coords, sea_state:int=2)->float:
    if not coords or len(coords)<2: return 1.0
    acc=0.0; n=0
    for (x1,y1),(x2,y2) in zip(coords[:-1], coords[1:]):
        xm=(x1+x2)/2; ym=(y1+y2)/2
        acc += _env_cost(xm,ym,sea_state)
        n+=1
    return acc/max(1,n)


from libs.maps.grids import cache_get, load_dataset, sample
from .multicost import _env_cost_ext

def env_penalty_for_path_ext(coords, sea_state:int=2)->float:
    ds_ref = cache_get("current_ds")
    if not ds_ref or 'path' not in ds_ref: 
        return 1.0
    ds = load_dataset(ds_ref['path'])
    acc=0.0; n=0
    for (x1,y1),(x2,y2) in zip(coords[:-1], coords[1:]):
        xm=(x1+x2)/2; ym=(y1+y2)/2
        gs = sample(ds, xm, ym, 0)
        acc += _env_cost_ext(gs)
        n += 1
    return acc/max(1,n)

def recommend_speed_kn(eff_kn: float, soc: float, pen: float)->float:
    # Reducir velocidad si el penalizador ambiental y bajo SoC lo requieren
    if soc < 30: eff_kn *= 0.85
    if pen > 1.2: eff_kn /= min(1.5, pen)
    return max(0.8, eff_kn)

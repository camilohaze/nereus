
from dataclasses import dataclass
from typing import List, Tuple
import math, copy
from .planner import env_penalty_for_path_unified
from libs.maps.constraints import load_constraints, classify_point

@dataclass
class PlanResult:
    coords: List[Tuple[float,float]]
    nm: float
    hours: float
    cost: float
    penalty_env: float
    restricted_hits: int

def _length_nm(coords):
    nm=0.0
    for (x1,y1),(x2,y2) in zip(coords[:-1], coords[1:]):
        dx=x2-x1; dy=y2-y1
        nm += math.hypot(dx,dy)*60.0  # approx deg->nm (1 deg ~ 60 nm)
    return nm

def _constraints_penalty(coords):
    cs = load_constraints()
    restrict=0
    for (x,y) in coords:
        c = classify_point(cs, x, y)
        if c=='NO_GO': return False, float('inf'), restrict
        if c=='RESTRICTED': restrict+=1
    return True, 1.0 + 0.02*restrict, restrict

def _time_window_penalty(hours: float, window: Tuple[float,float]|None):
    if not window: return 1.0
    a,b = window
    if hours < a: return 1.0 + (a-hours)*0.1
    if hours > b: return 1.0 + (hours-b)*0.2
    return 1.0

def evaluate(coords, eff_kn: float, sea_state:int, window=None)->PlanResult|None:
    ok, restr_pen, restrict_hits = _constraints_penalty(coords)
    if not ok: return None
    pen_env = env_penalty_for_path_unified(coords, sea_state)
    nm = _length_nm(coords)
    hours = (nm / max(0.1, eff_kn)) * pen_env
    hours *= restr_pen
    hours *= _time_window_penalty(hours, window)
    cost = hours  # proxy cost-time
    return PlanResult(coords=coords, nm=nm, hours=hours, cost=cost, penalty_env=pen_env, restricted_hits=restrict_hits)

def alternatives(base_coords: List[Tuple[float,float]], eff_kn: float, sea_state:int, window=None, k:int=5)->List[PlanResult]:
    """Generate up to k alternatives by nudging the middle waypoint +/- small deltas."""
    res=[]
    base = evaluate(base_coords, eff_kn, sea_state, window)
    if base: res.append(base)
    if len(base_coords)>=3:
        mid_i = len(base_coords)//2
        for delta in (-0.02, -0.01, 0.01, 0.02):
            alt = copy.deepcopy(base_coords)
            x,y = alt[mid_i]
            alt[mid_i] = (x+delta, y)
            r = evaluate(alt, eff_kn, sea_state, window)
            if r: res.append(r)
    res.sort(key=lambda r: r.cost)
    uniq=[]; seen=set()
    for r in res:
        key=round(r.cost,2)
        if key not in seen:
            uniq.append(r); seen.add(key)
        if len(uniq)>=k: break
    return uniq

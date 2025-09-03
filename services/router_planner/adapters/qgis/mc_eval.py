from __future__ import annotations


from typing import List, Tuple, Dict, Any
import numpy as np
from .energy_wave_planner import FieldSet, load_fieldset, cost_leg

def eval_route_stats(route: List[Tuple[float,float]], base_speed_kn: float, N:int=100, sigma_cur:float=0.25, sigma_hs:float=0.35)->Dict[str,Any]:
    fs = load_fieldset("data/maps")
    samples = []
    for i in range(N):
        jitter_cur = np.random.normal(0, sigma_cur)
        jitter_hs  = np.random.normal(0, sigma_hs)
        cost=0.0
        for k in range(len(route)-1):
            cost += cost_leg(route[k], route[k+1], fs, base_speed_kn, {'current':0.5,'wave':0.5})
        cost *= (1.0 + 0.25*abs(jitter_cur) + 0.25*abs(jitter_hs))
        samples.append(cost)
    return {
        "N": N,
        "mean_cost": float(np.mean(samples)),
        "std_cost": float(np.std(samples)),
        "p90_cost": float(np.percentile(samples, 90.0)),
        "p99_cost": float(np.percentile(samples, 99.0))
    }

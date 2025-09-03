from __future__ import annotations


import numpy as np, random, json
from typing import List, Tuple, Dict, Any
from .energy_wave_planner import FieldSet, load_fieldset, cost_leg

def mc_alternatives(route: List[Tuple[float,float]], base_speed_kn: float, N:int=50, sigma_cur:float=0.2, sigma_hs:float=0.3)->Dict[str,Any]:
    fs = load_fieldset("data/maps")
    # para cada variante de pesos de energy_wave_planner hicimos ya 5 rutas; aquí solo estimamos incertidumbre del costo agregando ruido
    results=[]
    for i in range(N):
        weights={'current':0.5,'wave':0.5}
        noise = {'cur': np.random.normal(0,sigma_cur), 'hs': np.random.normal(0,sigma_hs)}
        cost=0.0
        for k in range(len(route)-1):
            cost += cost_leg(route[k], route[k+1], fs, base_speed_kn, weights)
        cost *= (1.0 + 0.2*abs(noise['cur']) + 0.2*abs(noise['hs']))
        results.append(cost)
    return {"mean": float(np.mean(results)), "std": float(np.std(results)), "N": N}

from __future__ import annotations

import math
from typing import List, Dict, Any
from libs.contracts.mission_models import MissionPlan, RouteAlternative

def haversine_nm(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    R = 6371000.0
    dlat = math.radians(lat2-lat1)
    dlon = math.radians(lon2-lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
    d = 2 * R * math.asin(math.sqrt(a))
    return d / 1852.0

def compute_qgis_alternatives(plan: MissionPlan) -> List[RouteAlternative]:
    start = plan.start; goal = plan.goal
    base = haversine_nm(start[0], start[1], goal[0], goal[1])
    def mk(name, factor, risk):
        path = {"type":"LineString", "coordinates":[start, goal]}
        eta_h = max(0.1, (base*factor)/ max(0.1, 9.5))
        return RouteAlternative(name=name, distance_nm=round(base*factor,3), eta_hours=round(eta_h,2), risk_score=round(risk,3), path_geojson=path)
    alts = [
        mk("base", 1.0, 0.2),
        mk("energia", 1.03, 0.25),
        mk("evitacion", 1.07, 0.28),
        mk("clima", 0.98, 0.30),
        mk("backup", 1.12, 0.35),
    ]
    # ordenar por riesgo luego distancia
    alts = sorted(alts, key=lambda a: (a.risk_score, a.distance_nm))[:5]
    return alts

def compute_pareto(candidates: List[Dict[str, float]]) -> List[Dict[str, float]]:
    """Filtra frente de Pareto sobre (distance_nm, risk_score, energy_cost)."""
    if not candidates:
        return []
    front = []
    for i, c in enumerate(candidates):
        dominated = False
        for j, d in enumerate(candidates):
            if j == i: 
                continue
            if (d.get("distance_nm", 1e9) <= c.get("distance_nm", 1e9) and
                d.get("risk_score", 1e9) <= c.get("risk_score", 1e9) and
                d.get("energy_cost", 1e9) <= c.get("energy_cost", 1e9) and
                (d.get("distance_nm") < c.get("distance_nm") or d.get("risk_score") < c.get("risk_score") or d.get("energy_cost") < c.get("energy_cost"))):
                dominated = True
                break
        if not dominated:
            front.append(c)
    return front

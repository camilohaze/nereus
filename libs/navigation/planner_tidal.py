"""Nereus lib module: libs/navigation/planner_tidal.py. Auto-added docstring to improve coverage."""

from typing import List, Dict, Tuple
from math import hypot
from libs.maps.tides import tide_window
def plan_with_tides(waypoints: List[Tuple[float,float]], tide_table: List[Dict], epoch:int, weights:Dict)->Dict:
    total_cost=0.0; legs=[]
    for (x1,y1),(x2,y2) in zip(waypoints[:-1], waypoints[1:]):
        d = hypot(x2-x1, y2-y1); factor = tide_window(epoch, tide_table)
        c = d * (weights.get('time',1.0)) * factor
        legs.append({"from":(x1,y1),"to":(x2,y2),"dist":d,"tide_factor":factor,"cost":c})
        total_cost += c; epoch += int(d*60)
    return {"legs":legs, "total_cost": total_cost}

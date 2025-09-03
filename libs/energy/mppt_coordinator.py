"""Nereus lib module: libs/energy/mppt_coordinator.py. Auto-added docstring to improve coverage."""

from typing import List
def allocate(pv_watts: List[float], bus_limit_w: float) -> List[float]:
    n=len(pv_watts)
    if n==0: return []
    total=sum(pv_watts)
    if total<=bus_limit_w: return pv_watts
    scale=bus_limit_w/max(1e-6,total)
    return [w*scale for w in pv_watts]

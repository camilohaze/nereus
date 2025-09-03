"""Nereus lib module: libs/energy/mppt_coop.py. Auto-added docstring to improve coverage."""
from dataclasses import dataclass
from typing import List, Dict
@dataclass
class Panel:
    id: str; watts: float; temp_c: float
class MPPTCoordinator:
    def __init__(self, derate_hot_start: float = 0.003):
        self.derate=derate_hot_start
    def allocate(self, panels: List[Panel], bus_limit_w: float) -> Dict[str,float]:
        weights=[]
        for p in panels:
            t_over=max(0.0, p.temp_c-25.0)
            eff=max(0.6, 1.0 - self.derate*t_over)
            weights.append(eff)
        s=sum(weights) or 1.0
        return {p.id: bus_limit_w*(w/s) for p,w in zip(panels,weights)}

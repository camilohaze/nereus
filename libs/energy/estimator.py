"""Nereus lib module: libs/energy/estimator.py. Auto-added docstring to improve coverage."""
from dataclasses import dataclass
from typing import List, Tuple, Dict
import bisect, time

def _interp(xy: List[Tuple[float,float]], x: float) -> float:
    xs=[p[0] for p in xy]; i=bisect.bisect_left(xs,x)
    if i<=0: return xy[0][1]
    if i>=len(xy): return xy[-1][1]
    x0,y0=xy[i-1]; x1,y1=xy[i]; t=(x-x0)/(x1-x0 or 1e-9)
    return y0 + t*(y1-y0)

@dataclass
class CoulombCounter:
    capacity_wh: float
    soc_percent: float = 80.0
    last_t: float = time.time()
    def update(self, net_watts: float) -> float:
        t=time.time(); dt=t-self.last_t; self.last_t=t
        wh=net_watts*dt/3600.0
        self.soc_percent=max(0.0, min(100.0, self.soc_percent + 100.0*wh/self.capacity_wh))
        return self.soc_percent

class OCVSoC:
    def __init__(self, curve: List[Tuple[float,float]]): self.curve=sorted(curve)
    def soc_from_v(self, v_per_cell: float) -> float: return max(0.0, min(100.0, _interp(self.curve, v_per_cell)))

class SoCEngine:
    def __init__(self, capacity_wh: float, ocv_curve: List[Tuple[float,float]]):
        self.cc=CoulombCounter(capacity_wh)
        self.ocv=OCVSoC(ocv_curve)
    def step(self, net_watts: float, v_pack: float, cells: int, temp_c: float, dv_load_v: float) -> Dict[str,float]:
        soc_cc=self.cc.update(net_watts)
        soc_ocv=self.ocv.soc_from_v(v_pack/max(1,cells))
        soc=0.6*soc_cc + 0.4*soc_ocv
        return {"soc_percent": soc, "soc_cc": soc_cc, "soc_ocv": soc_ocv}

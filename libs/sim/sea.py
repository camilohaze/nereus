"""Nereus lib module: libs/sim/sea.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
@dataclass
class SeaState: beaufort:int; wave_m:float
def estimate(sea:int)->SeaState:
    wave = {0:0.0,1:0.1,2:0.3,3:0.6,4:1.0,5:2.0}.get(int(sea),0.3)
    return SeaState(sea,wave)

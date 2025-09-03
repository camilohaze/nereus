"""Nereus lib module: libs/navigation/controller.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
import math
from libs.utils.units import clamp
@dataclass
class NavState: x:float; y:float; heading:float; speed_kn:float
class Controller:
    def __init__(self,max_kn:float=3.5): self.max_kn=max_kn
    def step(self, st:NavState, wp:tuple, energy_pct:float)->NavState:
        sp=min(self.max_kn, max(1.0, self.max_kn*(0.5+0.5*energy_pct/100.0)))
        dx,dy=wp[0]-st.x, wp[1]-st.y
        desired=(math.degrees(math.atan2(dy,dx))%360) if (dx!=0 or dy!=0) else st.heading
        hdg=(0.8*st.heading+0.2*desired)%360
        step_nm=sp/60.0
        nx=st.x+step_nm*math.cos(math.radians(hdg))
        ny=st.y+step_nm*math.sin(math.radians(hdg))
        return NavState(nx,ny,hdg,sp)

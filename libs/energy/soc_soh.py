"""Nereus lib module: libs/energy/soc_soh.py. Auto-added docstring to improve coverage."""
from dataclasses import dataclass

@dataclass
class PackState:
    soc: float   # 0..1
    soh: float   # 0..1
    v: float
    i: float
    t: float

class SoCEstimator:
    def __init__(self, q_nom_ah: float):
        self.q_nom = q_nom_ah
        self.q = q_nom_ah*0.6
    def update(self, i_a: float, dt_s: float, v: float, t_c: float) -> PackState:
        self.q = max(0.0, min(self.q_nom, self.q - i_a*dt_s/3600.0))
        soc_coulomb = self.q/self.q_nom if self.q_nom else 0.0
        ocv_soc = min(1.0, max(0.0, (v-3.0)/1.2))
        soc = 0.8*soc_coulomb + 0.2*ocv_soc
        r_est = max(0.001, (v/(i_a+1e-6))-3.2)
        soh = max(0.5, min(1.0, 1.0 - 0.1*(r_est/0.02)))
        return PackState(soc=soc, soh=soh, v=v, i=i_a, t=t_c)

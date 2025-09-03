"""Nereus lib module: libs/energy/model_cal.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
import math
@dataclass
class PanelSpec:
    pmax_w: float; voc_v: float; isc_a: float; vmp_v: float; imp_a: float; temp_coeff_p: float = -0.0035
@dataclass
class BatterySpec:
    wh: float; v_nom: float = 24.0; r_int: float = 0.05; soc0: float = 0.7; soh: float = 1.0
def pv_power(spec: PanelSpec, irr_wm2: float, cell_t_c: float) -> float:
    return max(0.0, spec.pmax_w * (irr_wm2/1000.0) * (1.0 + spec.temp_coeff_p*(cell_t_c-25.0)))
def mppt_output(pv_w: float, eff: float = 0.95, bus_limit_w: float = 300.0) -> float:
    return min(bus_limit_w, pv_w * eff)
def battery_step(b: BatterySpec, net_w: float, dt_h: float) -> float:
    delta = net_w * dt_h; cap = b.wh * b.soh
    b.wh = max(0.0, min(cap, b.wh + delta)); return b.wh/max(1e-6,cap)

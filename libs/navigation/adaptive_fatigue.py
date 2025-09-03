"""Nereus lib module: libs/navigation/adaptive_fatigue.py. Auto-added docstring to improve coverage."""
from typing import Dict
# Regla de Miner simplificada: acumula daño por hora ~ (HS^m) / (limit^m)
def fatigue_increment(hs_m: float, m: float = 3.0, limit: float = 2.5) -> float:
    return max(0.0, (hs_m**m)/(limit**m))

def adaptive_speed(v_cmd: float, hs_m: float, fatigue_idx: float) -> float:
    # Si fatiga acumulada alta y hs alto → baja setpoint
    if fatigue_idx>1.0 and hs_m>1.2: v_cmd -= 0.2
    elif fatigue_idx>0.5 and hs_m>1.0: v_cmd -= 0.1
    elif fatigue_idx<0.2 and hs_m<0.8: v_cmd += 0.1
    return max(0.4, min(2.0, v_cmd))

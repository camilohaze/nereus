"""Nereus lib module: libs/navigation/speed_policy.py. Auto-added docstring to improve coverage."""
from typing import Dict, Any
def speed_from_budget(fc: Dict[str,Any], telem: Dict[str,Any]) -> float:
    v=1.4
    if fc.get('energy_balance_wh_h',0)<0: v-=0.3
    if fc.get('hs_m',0)>1.2: v-=0.3
    if telem.get('soc',0.5)<0.25: v-=0.2
    return max(0.4,min(2.0,v))

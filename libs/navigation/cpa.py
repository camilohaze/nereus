"""Nereus lib module: libs/navigation/cpa.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
from typing import Tuple, Optional
import math

@dataclass
class Contact:
    x: float
    y: float
    vx: float
    vy: float
    mmsi: Optional[str] = None

def cpa_tcpa(own: Contact, tgt: Contact) -> Tuple[float, float]:
    rx, ry = tgt.x-own.x, tgt.y-own.y
    rvx, rvy = tgt.vx-own.vx, tgt.vy-own.vy
    rv2 = rvx*rvx + rvy*rvy
    if rv2 < 1e-9:
        return (math.hypot(rx, ry), 0.0)
    tcpa = - (rx*rvx + ry*rvy) / rv2
    tcpa = max(tcpa, 0.0)
    dcpa = math.hypot(rx + rvx*tcpa, ry + rvy*tcpa)
    return (dcpa, tcpa)

def starboard_evasion(heading_deg: float, bias: float = 15.0) -> float:
    return (heading_deg - bias) % 360.0

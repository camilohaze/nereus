from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from .health_gate import GatePolicy, DEFAULT_GATE

class SafetyViolation(Exception):
    pass

@dataclass(frozen=True)
class Enclavamientos:
    hatch_closed: bool = True
    seals_ok: bool = True
    battery_locked: bool = True

# Retrocompatibilidad con código que importaba MAX_PAYLOAD_KG
MAX_PAYLOAD_KG = DEFAULT_GATE.payload_max

def enforce_all(weight_kg: float,
                depth_m: float,
                encl: Enclavamientos,
                policy: GatePolicy = DEFAULT_GATE) -> None:
    """Lanza SafetyViolation si alguna regla se incumple."""
    if weight_kg > policy.payload_max:
        raise SafetyViolation(f"payload_kg>{policy.payload_max}")
    if depth_m > policy.depth_hard:
        raise SafetyViolation(f"depth_m>{policy.depth_hard}")
    if not encl.hatch_closed:
        raise SafetyViolation("hatch_open")
    if not encl.seals_ok:
        raise SafetyViolation("seals_fail")
    if not encl.battery_locked:
        raise SafetyViolation("battery_unlocked")

def can_launch(weight_kg: float,
               depth_m: float = 0.0,
               hatch_closed: bool = True,
               seals_ok: bool = True,
               battery_locked: bool = True) -> bool:
    try:
        encl = Enclavamientos(hatch_closed=hatch_closed,
                              seals_ok=seals_ok,
                              battery_locked=battery_locked)
        enforce_all(weight_kg, depth_m, encl)
        return True
    except SafetyViolation:
        return False

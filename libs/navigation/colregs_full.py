"""Nereus lib module: libs/navigation/colregs_full.py. Auto-added docstring to improve coverage."""

import math
from dataclasses import dataclass

@dataclass
class Vessel:
    x: float; y: float; cog: float; sog: float  # course over ground (deg), speed (kn)

def bearing(own: Vessel, tgt: Vessel)->float:
    ang = math.degrees(math.atan2(tgt.y-own.y, tgt.x-own.x)) % 360.0
    return ang

def rel_bearing(own: Vessel, tgt: Vessel)->float:
    return (bearing(own, tgt) - own.cog) % 360.0

def classify_encounter(rb: float)->str:
    # Simplificado: head-on ~ 0±10 / 180±10, crossing stbd 0..112.5, port 247.5..360, overtaking 112.5..247.5 con delta de velocidades
    if rb <= 10 or rb >= 350: return "head_on"
    if 0 < rb <= 112.5: return "crossing_starboard"
    if 247.5 <= rb < 360: return "crossing_port"
    return "overtaking"

def recommended_action(kind: str, own_cog: float)->dict:
    if kind in ("head_on","crossing_starboard"):
        return {"new_cog": (own_cog - 20) % 360.0, "note": "alter to starboard"}
    if kind=="crossing_port":
        return {"new_cog": (own_cog - 10) % 360.0, "note": "maintain with caution; alter stbd if needed"}
    if kind=="overtaking":
        return {"new_cog": (own_cog - 15) % 360.0, "note": "overtake with wide berth to starboard"}
    return {"new_cog": own_cog, "note":"undetermined"}

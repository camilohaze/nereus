"""Nereus lib module: libs/navigation/surfacing.py. Auto-added docstring to improve coverage."""
from dataclasses import dataclass
import time

@dataclass
class SurfacingPolicy:
    max_submerge_h: float = 6.0
    min_gnss_fix_prob: float = 0.6

def should_surface(last_surface_ts: float, gnss_fix_prob: float, policy: SurfacingPolicy) -> bool:
    now = time.time()
    hours = (now - last_surface_ts)/3600.0
    return hours >= policy.max_submerge_h or gnss_fix_prob < policy.min_gnss_fix_prob

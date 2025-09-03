from __future__ import annotations

"""Nereus lib module: libs/sensors/mag_quality.py. Auto-added docstring to improve coverage."""

from typing import List, Tuple
import math

def quality_from_axes(rx:float, ry:float, rz:float)->float:
    # anisotropía simple -> calidad 1 - (spread/r_mean) clamp
    r_mean = max(1e-6, (rx+ry+rz)/3.0)
    spread = max(abs(rx-ry), abs(ry-rz), abs(rz-rx))
    q = max(0.0, 1.0 - (spread / max(r_mean,1e-6)))
    return min(1.0, q)

def quality_from_residual(residual_rms: float)->float:
    # residual 0 -> q=1, residual 0.2 -> q ~ 0, simple mapping
    return max(0.0, min(1.0, 1.0 - residual_rms/0.2))

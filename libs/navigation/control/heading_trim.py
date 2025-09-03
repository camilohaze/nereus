"""Nereus lib module: libs/navigation/control/heading_trim.py. Auto-added docstring to improve coverage."""

import math

def optimal_beta(cross_current_ms: float, speed_ms: float)->float:
    # ángulo en rad que compensa deriva aproximando pequeña ángulo
    if speed_ms <= 1e-3: return 0.0
    beta = math.degrees(math.atan2(cross_current_ms, speed_ms))
    return float(beta)

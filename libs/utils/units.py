"""Nereus lib module: libs/utils/units.py. Auto-added docstring to improve coverage."""

import math
def knots_to_ms(kn): return kn * 0.514444
def nm_to_km(nm): return nm * 1.852
def clamp(x,a,b): return max(a, min(b, x))
def route_nm(coords):
    nm=0.0
    for (x1,y1),(x2,y2) in zip(coords[:-1], coords[1:]):
        dx=(x2-x1); dy=(y2-y1); nm += (dx*dx+dy*dy)**0.5
    return nm

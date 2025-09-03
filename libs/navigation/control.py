"""Nereus lib module: libs/navigation/control.py. Auto-added docstring to improve coverage."""
import math, time
from typing import Tuple

def bearing_deg(a: Tuple[float,float], b: Tuple[float,float]) -> float:
    lon1, lat1 = map(math.radians, a)
    lon2, lat2 = map(math.radians, b)
    dlon = lon2 - lon1
    y = math.sin(dlon) * math.cos(lat2)
    x = math.cos(lat1)*math.sin(lat2) - math.sin(lat1)*math.cos(lat2)*math.cos(dlon)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0

def haversine_nm(a: Tuple[float,float], b: Tuple[float,float]) -> float:
    R = 6371000.0
    lon1, lat1 = map(math.radians, a)
    lon2, lat2 = map(math.radians, b)
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    h = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    d = 2 * R * math.asin(math.sqrt(h))
    return d / 1852.0

class HeadingPID:
    def __init__(self, kp=0.8, ki=0.05, kd=0.15, windup=20.0):
        self.kp=kp; self.ki=ki; self.kd=kd; self.windup=windup
        self.integral=0.0; self.prev_err=None; self.prev_t=None
    def reset(self):
        self.integral=0.0; self.prev_err=None; self.prev_t=None
    def step(self, target_deg: float, current_deg: float):
        t = time.monotonic()
        err = ((target_deg - current_deg + 540) % 360) - 180
        if self.prev_t is None:
            self.prev_t = t; self.prev_err = err
        dt = max(1e-3, t - self.prev_t)
        self.integral = max(-self.windup, min(self.windup, self.integral + err * dt))
        derivative = (err - self.prev_err)/dt if dt>0 else 0.0
        self.prev_err = err; self.prev_t = t
        out = self.kp*err + self.ki*self.integral + self.kd*derivative
        return max(-35, min(35, out))  # rudder_deg saturado

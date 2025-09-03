"""Nereus lib module: libs/energy/thermal.py. Auto-added docstring to improve coverage."""

import json, pathlib, os, time

CFG = pathlib.Path("data/configs/thermal.yaml")

def target_fan_speed(temp_c: float)->int:
    # curva simple
    if temp_c < 30: return 0
    if temp_c < 35: return 30
    if temp_c < 40: return 55
    if temp_c < 45: return 75
    return 100

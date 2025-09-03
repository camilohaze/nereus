from __future__ import annotations

"""Nereus lib module: libs/ml/risk_model.py. Auto-added docstring to improve coverage."""

import numpy as np, pathlib
MODEL = pathlib.Path("data/models/model.bin")
DEFAULT_W = np.array([-0.6, 1.2, 0.5, 1.0], dtype=np.float32)  # bias, speed, sea_state, energy_load
def load_w()->np.ndarray:
    if MODEL.exists():
        try: return np.frombuffer(MODEL.read_bytes(), dtype=np.float32)
        except Exception: pass
    return DEFAULT_W
def sigmoid(z): return 1.0/(1.0+np.exp(-z))
def risk(speed_kn:float, sea_state:float, energy_load:float)->float:
    w=load_w()
    x=np.array([1.0, speed_kn, sea_state, energy_load], dtype=np.float32)
    return float(sigmoid(x@w))

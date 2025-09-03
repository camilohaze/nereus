"""Nereus lib module: libs/ml/risk_lr.py. Auto-added docstring to improve coverage."""

import pathlib, numpy as np
MODEL = pathlib.Path("data/models/model.bin")
FEATURES = ["bias","speed_kn","sea_state","energy_load"]
DEFAULT_W = np.array([ -0.6, 1.2, 0.5, 1.0 ], dtype=np.float32)
def load_w():
    if MODEL.exists():
        try: return np.frombuffer(MODEL.read_bytes(), dtype=np.float32)
        except Exception: pass
    return DEFAULT_W
def sigmoid(z): return 1.0/(1.0+np.exp(-z))
def score(speed_kn:float, sea_state:float, energy_load:float)->float:
    w=load_w()
    x=np.array([1.0, speed_kn, sea_state, energy_load], dtype=np.float32)
    p=float(sigmoid(x@w))
    return p

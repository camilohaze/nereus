"""Nereus lib module: libs/ml/energy_forecast.py. Auto-added docstring to improve coverage."""

import numpy as np, joblib, pathlib
from dataclasses import dataclass
from sklearn.linear_model import Ridge
ART = pathlib.Path('data/models'); ART.mkdir(exist_ok=True, parents=True)
MODEL_PATH = ART / 'energy_ridge.joblib'
@dataclass
class EnergyFeatures: hour: float; day: int; sea_state: int; speed_kn: float; pv_watts: float
def _synth(n:int=200):
    rng=np.random.default_rng(7); X=[]; y=[]
    for _ in range(n):
        hour=int(rng.integers(0,24)); day=1 if 7<=hour<=18 else 0
        sea=int(rng.integers(0,6)); speed=float(rng.choice([2.0,2.5,3.0,3.5])); pv=(250.0+rng.normal(0,40))*day
        base=100.0 if day else 80.0; prop=120.0*(speed/3.0); pv_eff=0.82*pv; dwh=pv_eff-(base+prop)
        y.append(dwh); X.append([hour,day,sea,speed,pv])
    return np.array(X), np.array(y)
def train(X=None,y=None):
    if X is None or y is None: X,y=_synth(400)
    model=Ridge(alpha=1.0).fit(X,y); joblib.dump(model, MODEL_PATH); return True
def ensure():
    if not MODEL_PATH.exists(): train()
def predict(f:EnergyFeatures):
    ensure(); m=joblib.load(MODEL_PATH)
    import numpy as np; x=np.array([[f.hour,f.day,f.sea_state,f.speed_kn,f.pv_watts]],dtype=float)
    return float(m.predict(x)[0])

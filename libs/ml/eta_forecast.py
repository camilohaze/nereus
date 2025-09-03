"""Nereus lib module: libs/ml/eta_forecast.py. Auto-added docstring to improve coverage."""

import numpy as np, joblib, pathlib
from dataclasses import dataclass
from sklearn.linear_model import LinearRegression
ART=pathlib.Path('data/models'); ART.mkdir(exist_ok=True, parents=True)
MODEL_PATH=ART/'eta_lin.joblib'
@dataclass
class ETAFeatures: distance_nm: float; sea_state: int; avg_speed_kn: float
def _synth(n:int=200):
    rng=np.random.default_rng(3); X=[]; y=[]
    for _ in range(n):
        d=float(rng.uniform(2,120)); sea=int(rng.integers(0,6)); spd=float(rng.choice([2.0,2.5,3.0,3.5]))
        eff=spd*(1.0-0.06*sea); h=d/max(0.5,eff); y.append(h); X.append([d,sea,spd])
    return np.array(X), np.array(y)
def train(X=None,y=None):
    if X is None or y is None: X,y=_synth(400)
    model=LinearRegression().fit(X,y); joblib.dump(model, MODEL_PATH); return True
def ensure():
    if not MODEL_PATH.exists(): train()
def predict(f:ETAFeatures):
    ensure(); m=joblib.load(MODEL_PATH)
    import numpy as np; x=np.array([[f.distance_nm,f.sea_state,f.avg_speed_kn]],dtype=float)
    return float(m.predict(x)[0])

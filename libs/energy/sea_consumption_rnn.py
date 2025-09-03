"""Nereus lib module: libs/energy/sea_consumption_rnn.py. Auto-added docstring to improve coverage."""
import numpy as np
from dataclasses import dataclass

@dataclass
class RNNConfig:
    n_in: int = 4   # [v_kn, hs_m, tp_s, wind_kn]
    n_h: int = 8
    lr: float = 5e-3
    steps: int = 800

class SeaPowerRNN:
    def __init__(self, cfg: RNNConfig = RNNConfig()):
        self.cfg = cfg
        rng = np.random.default_rng(42)
        self.Wxh = rng.normal(scale=0.1, size=(cfg.n_in, cfg.n_h))
        self.Whh = rng.normal(scale=0.05, size=(cfg.n_h, cfg.n_h))
        self.Why = rng.normal(scale=0.1, size=(cfg.n_h, 1))
        self.bh  = np.zeros((cfg.n_h,))
        self.by  = np.array([50.0])  # base W

    def _step(self, x, h):
        h1 = np.tanh(x @ self.Wxh + h @ self.Whh + self.bh)
        y  = h1 @ self.Why + self.by
        return h1, y

    def fit(self, X):  # X: [T, 4], y: inferred synthetic power
        # entrenar contra un modelo físico aproximado (v^3 + hs*coef + viento)
        v = X[:,0]; hs=X[:,1]; tp=X[:,2]; wind=X[:,3]
        y_true = 40 + 20*v**3 + 15*hs + 0.3*wind
        h = np.zeros((self.cfg.n_h,))
        for _ in range(self.cfg.steps):
            # forward
            H=[]; Y=[]
            h = np.zeros((self.cfg.n_h,))
            for i in range(len(X)):
                h,y = self._step(X[i], h)
                H.append(h); Y.append(y[0])
            Y = np.array(Y); err = Y - y_true
            # backprop through time (truncado)
            dWxh = np.zeros_like(self.Wxh); dWhh = np.zeros_like(self.Whh); dWhy = np.zeros_like(self.Why)
            dbh = np.zeros_like(self.bh); dby = 0.0
            dh_next = np.zeros((self.cfg.n_h,))
            for t in reversed(range(len(X))):
                dy = err[t]
                dWhy += np.outer(H[t], dy)
                dby  += dy
                dh = (self.Why.flatten()*dy + dh_next) * (1 - H[t]*H[t])
                dbh += dh
                x_t = X[t]
                dWxh += np.outer(x_t, dh)
                h_prev = H[t-1] if t>0 else np.zeros_like(H[t])
                dWhh += np.outer(h_prev, dh)
                dh_next = self.Whh @ dh
            # update
            lr = self.cfg.lr/ max(1,len(X))
            self.Wxh -= lr*dWxh
            self.Whh -= lr*dWhh
            self.Why -= lr*dWhy
            self.bh  -= lr*dbh
            self.by  -= lr*dby

    def predict_power_w(self, v_kn: float, hs_m: float, tp_s: float, wind_kn: float) -> float:
        x = np.array([v_kn, hs_m, tp_s, wind_kn])
        h0 = np.zeros((self.cfg.n_h,))
        h,y = self._step(x, h0)
        return float(y[0])
# Singleton simple con pesos ya "pre-ajustados" por fit sintético en primera llamada
_model = None
def model():
    global _model
    if _model is None:
        _model = SeaPowerRNN()
        # Entrena una vez con datos sintéticos
        rng = np.random.default_rng(0)
        v = rng.uniform(0.4, 2.0, 400)
        hs = rng.uniform(0.2, 2.0, 400)
        tp = rng.uniform(4.0, 12.0, 400)
        wind = rng.uniform(0.0, 25.0, 400)
        X = np.vstack([v,hs,tp,wind]).T
        _model.fit(X)
    return _model

import numpy as np
from typing import Dict, Any

class AE:
    def __init__(self, n_in: int, n_h: int = 4, lr: float = 1e-2, steps: int = 500):
        rng = np.random.default_rng(123)
        self.W1 = rng.normal(scale=0.1, size=(n_in, n_h))
        self.b1 = np.zeros((n_h,))
        self.W2 = rng.normal(scale=0.1, size=(n_h, n_in))
        self.b2 = np.zeros((n_in,))
        self.lr = lr; self.steps = steps

    def _tanh(self, x): return np.tanh(x)
    def _dtanh(self, y): return 1 - y*y

    def fit(self, X: np.ndarray):
        X = np.asarray(X, dtype=float)
        for _ in range(self.steps):
            # forward
            H = self._tanh(X @ self.W1 + self.b1)
            Y = H @ self.W2 + self.b2
            E = Y - X
            # backprop
            dW2 = H.T @ E / len(X)
            db2 = E.mean(axis=0)
            dH = E @ self.W2.T * self._dtanh(H)
            dW1 = X.T @ dH / len(X)
            db1 = dH.mean(axis=0)
            # update
            self.W2 -= self.lr*dW2; self.b2 -= self.lr*db2
            self.W1 -= self.lr*dW1; self.b1 -= self.lr*db1

    def score(self, x: np.ndarray) -> float:
        H = self._tanh(x @ self.W1 + self.b1)
        Y = H @ self.W2 + self.b2
        e = Y - x
        return float(np.mean(e*e))

def detect(series: Dict[str, list], threshold: float = 0.02) -> Dict[str, Any]:
    """ series: {'irr_wm2':[], 'pv_wh':[], 'cons_w':[], 'soc':[]} """
    keys = sorted(series.keys())
    X = np.asarray([series[k] for k in keys], dtype=float).T
    if len(X)<32: return {'ok':False, 'reason':'few_samples'}
    ae = AE(n_in=X.shape[1])
    ae.fit(X[:max(32, int(0.6*len(X)))])
    scores = [ae.score(X[i]) for i in range(len(X))]
    flags = [i for i,s in enumerate(scores) if s>threshold]
    return {'ok':True, 'keys':keys, 'scores':scores, 'anomalies_idx':flags, 'threshold':threshold}

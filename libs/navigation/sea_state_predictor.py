
from collections import deque
import statistics, time

class SeaStatePredictor:
    """Detecta aumento sostenido de SS. Si sube > umbral por ventana, recomienda micro-loiter."""
    def __init__(self, win_sec:int=3600, step:int=60, rise_thresh:float=0.7):
        self.step=step; self.buf=deque(maxlen=max(2,win_sec//step)); self.rise_thresh=rise_thresh
    def feed(self, ss:float):
        self.buf.append((time.time(), float(ss)))
    def should_loiter(self)->bool:
        if len(self.buf)<3: return False
        ss_vals=[v for _,v in self.buf]
        if max(ss_vals)-min(ss_vals) < self.rise_thresh: return False
        # tendencia creciente simple: últimas N mayores que primeras N
        n=len(ss_vals)//3 or 1
        return (sum(ss_vals[-n:])/n) > (sum(ss_vals[:n])/n) + (self.rise_thresh/2.0)

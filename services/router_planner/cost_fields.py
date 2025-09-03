
import math, yaml, os

CFG_PATH = os.environ.get("ROUTING_COSTS_CFG", "data/configs/routing_costs.yaml")

def _penalty(val, thr1, thr2, c1, c2, invert=False):
    if invert:
        # Mejoras cuando la condición ayuda (corriente a favor)
        if val >= thr2: return c2
        if val >= thr1: return c1
        return 1.0
    else:
        if val >= thr2: return c2
        if val >= thr1: return c1
        return 1.0

class MeteoCost:
    def __init__(self, cfg_path=CFG_PATH):
        self.cfg_path = cfg_path
        self.cfg = {}
        self.load()

    def load(self):
        with open(self.cfg_path,"r",encoding="utf-8") as f:
            self.cfg = yaml.safe_load(f) or {}

    def edge_cost(self, base_dist_nm: float, speed_kn: float, wave_h: float, wind_kn: float, current_kn: float):
        w = self.cfg.get("weights", {"energy":0.6,"time":0.3,"risk":0.1})
        m = self.cfg.get("meteo_penalties", {})
        # Tiempo y energía base
        time_h = base_dist_nm / max(speed_kn, 0.1)
        energy = base_dist_nm * (1.0 + 0.02*max(wind_kn-10, 0)) # crude drag vs viento
        # Penalidades
        pw = _penalty(wave_h,  m.get("wave_h",{}).get("thr1",0.8), m.get("wave_h",{}).get("thr2",1.5),
                      m.get("wave_h",{}).get("cost1",1.1), m.get("wave_h",{}).get("cost2",1.4))
        pwi= _penalty(wind_kn, m.get("wind_kn",{}).get("thr1",14),  m.get("wind_kn",{}).get("thr2",22),
                      m.get("wind_kn",{}).get("cost1",1.1), m.get("wind_kn",{}).get("cost2",1.3))
        pc = _penalty(current_kn, m.get("current_kn",{}).get("thr1",1.0), m.get("current_kn",{}).get("thr2",2.0),
                      m.get("current_kn",{}).get("cost1",0.9), m.get("current_kn",{}).get("cost2",0.8), invert=True)
        # Agregar factores
        cost = w["energy"]*(energy*pw*pwi/pc) + w["time"]*(time_h) + w["risk"]*(pw*pwi)
        return float(cost)

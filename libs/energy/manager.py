
def recommend_speed_by_energy(soc: float, rec_speed_kn: float, pen: float, shed_level:int=0)->float:
    v = rec_speed_kn
    if soc < 30 or shed_level>0: v *= 0.9
    if soc < 20: v *= 0.85
    if pen < 0.95 and soc > 60: v *= 1.05
    return max(0.8, min(5.0, v))



class EnergyManager:
    """Gestor de energía: integra PV, hidro y BMS para presupuesto horario."""
    def __init__(self, capacity_wh, soc=0.8):
        self.capacity_wh = float(capacity_wh)
        self.soc = max(0.0, min(1.0, float(soc)))
    def budget(self, pv_wh=0.0, load_wh=0.0, hydro_wh=0.0):
        delta = float(pv_wh) + float(hydro_wh) - float(load_wh)
        e = self.soc*self.capacity_wh + delta
        e = max(0.0, min(self.capacity_wh, e))
        self.soc = e/self.capacity_wh
        return {"soc": self.soc, "delta_wh": delta}
    def estimate_soc(self):
        return self.soc
    def update(self, **kwargs):
        return self.budget(**kwargs)

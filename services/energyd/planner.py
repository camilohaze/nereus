
import yaml, math

CFG = "data/configs/energy_planner.yaml"

class EnergyPlanner:
    def __init__(self, cfg_path=CFG):
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8")) or {}
        self.horizon_days = int(self.cfg.get("horizon_days", 5))
        self.dt_h = float(self.cfg.get("time_step_h", 1))
        self.weights = self.cfg.get("objective", {}).get("weights", {"eta":0.4,"energy":0.6})
        self.profiles = self.cfg.get("profiles", {})
        self.max_speed = float(self.cfg.get("max_speed_kn", 11.0))
        self.min_batt = float(self.cfg.get("min_battery_pct", 20))

    def _segments(self):
        return int((24*self.horizon_days)/self.dt_h)

    def plan(self, distance_nm: float, battery_pct: float, inputs: dict|None=None) -> dict:
        """
        distance_nm: distancia restante a destino en millas náuticas
        battery_pct: SOC actual [0..100]
        inputs: {'solar_forecast_kw': [...], 'wind_kn': [...], 'wave_h':[...]} por hora
        """
        N = self._segments()
        inp = inputs or self.cfg.get("inputs", {})
        solar = (inp.get("solar_forecast_kw") or [0.0])*N
        wind  = (inp.get("wind_kn") or [10.0])*N
        wave  = (inp.get("wave_h") or [0.5])*N

        schedule = []
        dist_left = float(distance_nm)
        batt = float(battery_pct)
        tot_energy = 0.0
        eta_h = 0.0

        # estrategia codiciosa ponderada por energía disponible/condiciones
        for i in range(N):
            if dist_left <= 0:
                schedule.append({"t": i*self.dt_h, "profile": "idle", "speed_kn": 0.0, "dist_nm": 0.0, "batt_pct": batt})
                continue
            # preferir perfiles que reduzcan energía si viento/oleaje son altos o solar es bajo
            cond_penalty = 1.0 + 0.02*max(wind[i]-10.0, 0) + 0.1*max(wave[i]-1.0, 0)
            solar_bonus = 1.0 - min(0.3, 0.05*max(solar[i],0))  # más solar -> menor costo
            best = None; best_score = 1e9
            for name, p in self.profiles.items():
                v = min(self.max_speed, float(p.get("speed_kn", 7.0)))
                energy = v * float(p.get("energy_coef", 1.0)) * cond_penalty * solar_bonus
                # costo objetivo: combinar tiempo y energía
                time_cost = (dist_left/max(v,0.1))
                score = self.weights["eta"]*time_cost + self.weights["energy"]*energy
                if batt <= self.min_batt and name!="stealth":
                    # penalizar si la batería está por debajo del mínimo y no estamos en perfil de ahorro
                    score *= 1.2
                if score < best_score:
                    best_score = score; best = (name, v, energy)
            # avanzar
            name, v, e = best
            step_dist = v*self.dt_h
            dist_advance = min(dist_left, step_dist)
            dist_left -= dist_advance
            # energía "unidades" heurística
            tot_energy += e*self.dt_h
            eta_h += self.dt_h
            # simple batería: suponemos que energía proporcional baja SOC si no hay solar neto (solo heurística)
            net_drain = max(0.0, e - (solar[i]*0.2))  # 0.2 factor de carga a batería
            batt = max(0.0, batt - 0.02*net_drain)
            schedule.append({"t": i*self.dt_h, "profile": name, "speed_kn": v, "dist_nm": dist_advance, "batt_pct": round(batt,2)})
            if dist_left <= 0:
                break

        return {"eta_h": round(eta_h,2), "energy_units": round(tot_energy,2), "schedule": schedule, "arrived": dist_left<=0, "dist_left_nm": round(dist_left,2)}


# [AUTO] per-capsule overrides
def set_capsule(self, capsule_id:str|None):
    """Selecciona cápsula para aplicar overrides de calibración (si existen)."""
    self._capsule_id = capsule_id
    try:
        from .calibrate import ProfileCalibrator
        pc = ProfileCalibrator()
        if capsule_id:
            self.profiles = pc.get_profiles_for(capsule_id)
    except Exception:
        pass

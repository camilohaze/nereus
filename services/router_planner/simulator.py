
from .cost_fields import MeteoCost

class RouteSimulator:
    def __init__(self, cfg_path="data/configs/routing_costs.yaml"):
        self.mc = MeteoCost(cfg_path)

    def simulate(self, routes, env, speed_kn: float):
        """
        routes: lista de rutas; cada ruta es lista de segmentos con 'dist_nm'
        env: dict con 'wave_h','wind_kn','current_kn' (puede ser valor o lista por segmento)
        speed_kn: velocidad de crucero
        """
        results = []
        for ridx, route in enumerate(routes):
            tot_cost = 0.0; tot_time_h = 0.0; tot_energy = 0.0
            for sidx, seg in enumerate(route):
                wave = env["wave_h"][sidx] if isinstance(env["wave_h"],(list,tuple)) else env["wave_h"]
                wind = env["wind_kn"][sidx] if isinstance(env["wind_kn"],(list,tuple)) else env["wind_kn"]
                curr = env["current_kn"][sidx] if isinstance(env["current_kn"],(list,tuple)) else env["current_kn"]
                c = self.mc.edge_cost(seg["dist_nm"], speed_kn, wave, wind, curr)
                t = seg["dist_nm"]/max(speed_kn,0.1)
                e = seg["dist_nm"]*(1.0 + 0.02*max(wind-10,0))  # misma heurística que cost_fields
                tot_cost += c; tot_time_h += t; tot_energy += e
            results.append({"route_idx": ridx, "cost": float(tot_cost), "eta_h": float(tot_time_h), "energy_units": float(tot_energy)})
        # elegir mejor por coste y también reportar el mínimo ETA
        best_cost = min(results, key=lambda r: r["cost"])
        best_eta  = min(results, key=lambda r: r["eta_h"])
        return {"results": results, "best_cost": best_cost, "best_eta": best_eta}



def simulate_segmented(self, routes, envs, speed_kn: float):
    """
    envs: lista de dicts (uno por ruta) con wave_h/wind_kn/current_kn por segmento
    """
    results = []
    for ridx, route in enumerate(routes):
        env = envs[ridx]
        tot_cost = 0.0; tot_time_h = 0.0; tot_energy = 0.0
        for sidx, seg in enumerate(route):
            wave = env["wave_h"][sidx] if isinstance(env["wave_h"],(list,tuple)) else env["wave_h"]
            wind = env["wind_kn"][sidx] if isinstance(env["wind_kn"],(list,tuple)) else env["wind_kn"]
            curr = env["current_kn"][sidx] if isinstance(env["current_kn"],(list,tuple)) else env["current_kn"]
            c = self.mc.edge_cost(seg["dist_nm"], speed_kn, wave, wind, curr)
            t = seg["dist_nm"]/max(speed_kn,0.1)
            e = seg["dist_nm"]*(1.0 + 0.02*max(wind-10,0))
            tot_cost += c; tot_time_h += t; tot_energy += e
        results.append({"route_idx": ridx, "cost": float(tot_cost), "eta_h": float(tot_time_h), "energy_units": float(tot_energy)})
    best_cost = min(results, key=lambda r: r["cost"])
    best_eta  = min(results, key=lambda r: r["eta_h"])
    return {"results": results, "best_cost": best_cost, "best_eta": best_eta}

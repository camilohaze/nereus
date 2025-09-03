
import yaml

CFG = "data/configs/realtime_sea.yaml"

def sea_state_index(wave_h: float, wind_kn: float, current_kn: float)->tuple[str,float]:
    """
    Devuelve ('calm'|'moderate'|'rough', severidad 0..1)
    """
    # Heurística: olas > 2 m o viento > 22 kn => rough
    #             olas > 1 m o viento > 12 kn => moderate
    s = 0.0
    s += max(0.0, (wave_h - 1.0))*0.4
    s += max(0.0, (wind_kn - 12.0))*0.02
    s += max(0.0, (current_kn - 1.5))*0.1
    label = "calm"
    if wave_h > 2.0 or wind_kn > 22.0:
        label = "rough"; s = min(1.0, s+0.5)
    elif wave_h > 1.0 or wind_kn > 12.0:
        label = "moderate"; s = min(1.0, s+0.2)
    return label, max(0.0, min(1.0, s))

def adjust_for_sea(speed_kn: float, env)->tuple[float, dict]:
    """Devuelve (speed_cap_ajustada, weights_mul) a partir del estado del mar promedio del env."""
    cfg = yaml.safe_load(open(CFG,"r",encoding="utf-8"))
    # promedio simple
    def _avg(x):
        if isinstance(x, (list,tuple)) and x:
            return sum(x)/len(x)
        return float(x or 0.0)
    wave = _avg(env.get("wave_h", 0.5))
    wind = _avg(env.get("wind_kn", 10.0))
    curr = _avg(env.get("current_kn", 0.0))
    label, sev = sea_state_index(wave, wind, curr)
    scfg = cfg.get("speed_cap", {"calm": 11.0, "moderate": 9.0, "rough": 7.0})
    cap = scfg.get(label, speed_kn)
    wadj = {"energy": 1.0, "eta": 1.0}
    if label == "rough":
        wadj["energy"] = float(cfg.get("weights_adjust",{}).get("rough_energy_mul", 1.15))
        wadj["eta"]    = float(cfg.get("weights_adjust",{}).get("rough_eta_mul", 1.0))
    return float(cap), wadj

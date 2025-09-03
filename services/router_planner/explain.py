
import json, time
from .eco_route import EcoRoutePlanner

def explain_choice(capsule_id, routes, env, speed_kn, battery_pct, distance_nm, signer=None):
    """
    Ejecuta choose_online_realtime_nogo y devuelve un 'rationale' con
    métricas por ruta, pesos empleados, penalizaciones y motivo de descarte.
    signer: callable(topic, bytes)->envelope (compatible con telemetry_sign.sign)
    """
    eco = EcoRoutePlanner()
    start = time.time()
    res = eco.choose_online_realtime_nogo(capsule_id, routes, env, speed_kn, battery_pct, distance_nm)
    rationale = {
        "ts": int(start),
        "capsule": capsule_id,
        "pick": res.get("pick"),
        "routes": [],
    }
    for r in res.get("routes", []):
        rationale["routes"].append({
            "route_idx": r["route_idx"],
            "score": r["score"],
            "eta_h": r.get("eta_h"),
            "energy_units": r.get("energy_units"),
            "feasible_energy": r.get("feasible_energy"),
            "nogo_penalty": r.get("nogo_penalty", 1.0),
        })
    # Firmar opcionalmente
    if signer:
        payload = json.dumps(rationale, separators=(",",":"), ensure_ascii=False).encode()
        envl = signer("router/rationale", payload)
        return {"rationale": rationale, "signed": envl}
    return {"rationale": rationale}

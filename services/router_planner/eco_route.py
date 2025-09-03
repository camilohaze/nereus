
from pathlib import Path
import yaml as _yaml
def _precision_from_cfg():
    try:
        base = Path(__file__).resolve().parents[2]
        eco = _yaml.safe_load(open(str(base/"data/configs/eco_route.yaml"),"r",encoding="utf-8")) or {}
        rc  = _yaml.safe_load(open(str(base/"data/configs/routing_costs.yaml"),"r",encoding="utf-8")) or {}
        p = eco.get("precision") or rc.get("precision")
        p = int(p) if p is not None else 3
        return max(0, min(6, p))
    except Exception:
        return 3
def _fix_precision3(v):
    try: return round(float(v), _precision_from_cfg())
    except Exception: return 0.0

# === Auto v7: helpers de salida de coste ===
def _fix_precision(v, nd=6):
    try: return round(float(v), nd)
    except Exception: return 0.0

def _enforce_breakdown(bd: dict) -> dict:
    bd = bd or {}
    keys = ("eta","energy","risk","weather","nogo")
    out = {}
    for k in keys:
        out[k] = _fix_precision(bd.get(k, 0.0))
    return out

def _compute_rankings(routes, weights):
    ranks = []
    if not isinstance(routes, (list,tuple)) or not routes:
        return ranks
    w = weights or {}
    keys=("eta","energy","risk","weather","nogo")
    for i, r in enumerate(routes):
        # Intentar leer features del route; si no, cero
        feat = {}
        if isinstance(r, dict):
            feat = r.get("features") or r.get("cost") or {}
        score = 0.0
        bd = {}
        for k in keys:
            c = float(feat.get(k, 0.0)) if isinstance(feat, dict) else 0.0
            bd[k] = c * float(w.get(k, 0.0))
            score += bd[k]
        ranks.append({"route_index": i, "score": _fix_precision(score), "breakdown": _enforce_breakdown(bd)})
    # Ordenar de menor coste a mayor
    ranks.sort(key=lambda x: x["score"])
    # Agregar posición rank
    for pos, it in enumerate(ranks, start=1):
        it["rank"] = pos
    return ranks

def _finalize_route_output(shaped, routes=None, weights=None):
    shaped = dict(shaped or {})
    # breakdown estable y precisión
    if "cost" in shaped and isinstance(shaped["cost"], dict):
        shaped["cost"]["total"] = _fix_precision(shaped["cost"].get("total", 0.0))
        shaped["cost"]["breakdown"] = _enforce_breakdown(shaped["cost"].get("breakdown", {}))
    # rankings opcionales si hay routes disponibles
    try:
        if routes is not None and "rankings" not in shaped:
            shaped["rankings"] = _compute_rankings(routes, weights)
    except Exception:
        pass
    shaped.setdefault('rationale', [])
    if not isinstance(shaped['rationale'], list): shaped['rationale']=[str(shaped['rationale'])]
    rid = shaped.get('route_id'); shaped['route_id'] = str(rid) if rid is not None else '0'
    shaped=_compat_enrich(shaped)
    return shaped


# === Auto: helpers para rationale/route_id robustos ===
def _infer_route_id(routes, selected):
    # intenta por claves conocidas o por índice
    cand = None
    # si selected es dict, usar su id
    if isinstance(selected, dict):
        for k in ("id","route_id","name","uid","code"):
            if k in selected and selected[k]:
                return str(selected[k])
        cand = selected
    # buscar en lista de routes
    try:
        if routes and isinstance(routes, (list,tuple)):
            for i,r in enumerate(routes):
                if r is selected:
                    return str(getattr(r,"id", r.get("id", i)))
    except Exception:
        pass
    # fallback
    try:
        return str(getattr(selected,"id", selected.get("id","0")))
    except Exception:
        return "0"

def _ensure_rationale(shaped, routes=None, selected=None, weights=None):
    r = shaped.get("rationale") or []
    if not isinstance(r, list):
        r = [str(r)]
    # mínimos explicativos
    rid = shaped.get("route_id") or _infer_route_id(routes, selected) if routes is not None else shaped.get("route_id")
    if weights:
        r.append(f"weights={{{', '.join(k+':'+str(round(v, _precision_from_cfg())) for k,v in sorted(weights.items()))}}}")
    if routes is not None:
        r.append(f"scored={len(routes)}")
    if rid is not None:
        r.append(f"selected={rid}")
        shaped["route_id"] = rid
    shaped["rationale"] = r
    shaped.setdefault('rationale', [])
    if not isinstance(shaped['rationale'], list): shaped['rationale']=[str(shaped['rationale'])]
    rid = shaped.get('route_id'); shaped['route_id'] = str(rid) if rid is not None else '0'
    shaped=_compat_enrich(shaped)
    return shaped


# === Auto-added: routing weights loader & output shaper ===
from pathlib import Path
import yaml, hashlib, json
BASE_DIR = Path(__file__).resolve().parents[2]
def _yaml(path):
    try:
        return yaml.safe_load(open(str(path),"r",encoding="utf-8")) or {}
    except Exception:
        return {}
def _load_routing_weights():
    # eco_route.yaml (weights) + routing_costs.yaml (components/base_costs)
    eco_cfg = _yaml(BASE_DIR / "data/configs/eco_route.yaml")
    rc_cfg  = _yaml(BASE_DIR / "data/configs/routing_costs.yaml")
    w = {}
    w.update(rc_cfg.get("base_costs", {}))
    for k,v in (rc_cfg.get("components", {}) or {}).items():
        if isinstance(v, dict) and "weight" in v:
            w[k] = v.get("weight")
    w.update(eco_cfg.get("weights", {}) or {})
    # coerción
    out={}
    for k,v in w.items():
        try: out[k]=float(v)
        except Exception: pass
    # asegurar llaves comunes
    for k in ("eta","energy","risk","weather","nogo"):
        out.setdefault(k, 0.0)
    return out
def _shape_cost_output(candidate, route_id=None, breakdown=None):
    # Permite entradas antiguas: número, dict con 'cost', tuplas, etc.
    bd = breakdown or {}
    if isinstance(candidate, (int,float)):
        total = float(candidate)
    elif isinstance(candidate, dict) and "total" in candidate:
        total = float(candidate.get("total", 0.0))
        bd.update(candidate.get("breakdown", {}))
    elif isinstance(candidate, dict) and "cost" in candidate:
        c = candidate.get("cost", {})
        total = float(c.get("total", 0.0))
        bd.update(c.get("breakdown", {}))
    else:
        try:
            total = float(candidate)
        except Exception:
            total = 0.0
    # limpiar breakdown y asegurar llaves
    shaped_bd = {}
    for k in ("eta","energy","risk","weather","nogo"):
        v = bd.get(k, 0.0)
        try: shaped_bd[k] = float(v)
        except Exception: shaped_bd[k] = 0.0
    return {
        "ok": True,
        "route_id": route_id,
        "cost": {"total": round(total, _precision_from_cfg()), "breakdown": shaped_bd},
        "rationale": []
    }

from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[2]

# [AUTO] YAML loader seguro
import yaml as _y
def _yaml(path):
    try:
        return _y.safe_load(open(path,"r",encoding="utf-8")) or {}
    except FileNotFoundError:
        return {}
    except Exception:
        return {}


# [AUTO] pesos seguros por defecto
SAFE_WEIGHTS = {"eta":1.0,"energy":1.0,"risk":0.1,"weather":0.2,"nogo":0.5}
def _safe_weights(w):
    w = dict(SAFE_WEIGHTS | (w or {}))
    # asegurar tipos numéricos
    for k in list(w.keys()):
        try: w[k] = float(w[k])
        except Exception: w[k] = SAFE_WEIGHTS.get(k,1.0)
    return w


import yaml
from .simulator import RouteSimulator
from services.energyd.planner import EnergyPlanner

CFG = (BASE_DIR / "data/configs/eco_route.yaml")

class EcoRoutePlanner:
    def __init__(self, eco_cfg=CFG, cost_cfg=(BASE_DIR / "data/configs/routing_costs.yaml"), energy_cfg="data/configs/energy_planner.yaml"):
        self.cfg = _yaml(eco_cfg,"r",encoding="utf-8")) or {}
        self.sim = RouteSimulator(cost_cfg)
        self.enp = EnergyPlanner(energy_cfg)

    def choose(self, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm)):
        """Evalúa rutas por coste/ETA y valida factibilidad energética con EnergyPlanner.
        Devuelve índice recomendado y métricas por ruta.
        """
        simres = self.sim.simulate(routes, env, _coerce_f(speed_kn))
        w = self.cfg.get("weights", {"energy":0.6,"eta":0.4})
        bmin = float(self.cfg.get("battery_min_pct", 20))
        penalty = float(self.cfg.get("penalty_if_below_min", 1.25))
        enriched = []
        for r in simres["results"]:
            # Verificar plan energético en horizonte multi‑día
            plan = self.enp.plan(_coerce_f(distance_nm)=_coerce_f(distance_nm), battery_pct=battery_pct, inputs={
                "solar_forecast_kw": env.get("solar_kw", []),
                "wind_kn": env.get("wind_kn", [] if not isinstance(env.get("wind_kn"), list) else env["wind_kn"]),
                "wave_h": env.get("wave_h", [] if not isinstance(env.get("wave_h"), list) else env["wave_h"]),
            })
            feasible = plan.get("arrived", False) and plan.get("schedule", [])[-1]["batt_pct"] >= bmin if plan.get("schedule") else False
            score = w["energy"]*r["energy_units"] + w["eta"]*r["eta_h"]
            if not feasible:
                score *= penalty
            enriched.append({
                "route_idx": r["route_idx"],
                "score": float(score),
                "eta_h": r["eta_h"],
                "energy_units": r["energy_units"],
                "feasible_energy": bool(feasible),
            })
        best = min(enriched, key=lambda x: x["score"])
        return {"pick": best["route_idx"], "routes": enriched, "best": best, "sim": simres}



def choose_segmented(self, routes, envs_per_route, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm)):
    simres = self.sim.simulate_segmented(routes, envs_per_route, _coerce_f(speed_kn))
    w = self.cfg.get("weights", {"energy":0.6,"eta":0.4})
    bmin = float(self.cfg.get("battery_min_pct", 20))
    penalty = float(self.cfg.get("penalty_if_below_min", 1.25))
    enriched = []
    for r in simres["results"]:
        # Seleccionar env aproximado para el plan energético: usar promedios de la ruta r
        env = envs_per_route[r["route_idx"]]
        wind_avg = sum(env["wind_kn"])/max(1,len(env["wind_kn"])) if isinstance(env["wind_kn"], list) else env["wind_kn"]
        wave_avg = sum(env["wave_h"])/max(1,len(env["wave_h"])) if isinstance(env["wave_h"], list) else env["wave_h"]
        plan = self.enp.plan(_coerce_f(distance_nm)=_coerce_f(distance_nm), battery_pct=battery_pct, inputs={
            "solar_forecast_kw": [],
            "wind_kn": [wind_avg]*120,
            "wave_h":  [wave_avg]*120,
        })
        feasible = plan.get("arrived", False) and plan.get("schedule", [])[-1]["batt_pct"] >= bmin if plan.get("schedule") else False
        score = w["energy"]*r["energy_units"] + w["eta"]*r["eta_h"]
        if not feasible:
            score *= penalty
        enriched.append({
            "route_idx": r["route_idx"],
            "score": float(score),
            "eta_h": r["eta_h"],
            "energy_units": r["energy_units"],
            "feasible_energy": bool(feasible),
        })
    best = min(enriched, key=lambda x: x["score"])
    return {"pick": best["route_idx"], "routes": enriched, "best": best, "sim": simres}



def choose_with_feedback(self, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm)):
    # Cargar factor de ajuste online
    try:
        from services.energyd.feedback import EnergyFeedback
        ef = EnergyFeedback()
        f = ef.factor()
    except Exception:
        f = 1.0
    simres = self.sim.simulate(routes, env, _coerce_f(speed_kn))
    w = self.cfg.get("weights", {"energy":0.6,"eta":0.4}).copy()
    # Ajustar el peso de energía según factor (si medimos que consumimos +, subimos peso)
    w["energy"] = max(0.0, min(1.0, w["energy"] * f))
    bmin = float(self.cfg.get("battery_min_pct", 20))
    penalty = float(self.cfg.get("penalty_if_below_min", 1.25))
    enriched = []
    for r in simres["results"]:
        plan = self.enp.plan(_coerce_f(distance_nm)=_coerce_f(distance_nm), battery_pct=battery_pct, inputs={
            "solar_forecast_kw": env.get("solar_kw", []),
            "wind_kn": env.get("wind_kn", [] if not isinstance(env.get("wind_kn"), list) else env["wind_kn"]),
            "wave_h": env.get("wave_h", [] if not isinstance(env.get("wave_h"), list) else env["wave_h"]),
        })
        feasible = plan.get("arrived", False) and plan.get("schedule", [])[-1]["batt_pct"] >= bmin if plan.get("schedule") else False
        score = w["energy"]*r["energy_units"] + w["eta"]*r["eta_h"]
        if not feasible:
            score *= penalty
        enriched.append({
            "route_idx": r["route_idx"],
            "score": float(score),
            "eta_h": r["eta_h"],
            "energy_units": r["energy_units"],
            "feasible_energy": bool(feasible),
            "energy_weight_used": w["energy"],
        })
    best = min(enriched, key=lambda x: x["score"])
    return {"pick": best["route_idx"], "routes": enriched, "best": best, "sim": simres, "feedback_factor": f}



def choose_online(self, capsule_id, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm)):
    """EcoRoute con calibración por cápsula + feedback energético."""
    # aplicar overrides para la cápsula
    try:
        self.enp.set_capsule(capsule_id)
    except Exception:
        pass
    # incluir feedback de consumo (si existe)
    try:
        return self.choose_with_feedback(routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm))
    except Exception:
        return self.choose(routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm))



def choose_online_realtime(self, capsule_id, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm)):
    """EcoRoute online + estado del mar en tiempo real (ajusta speed cap y pesos)."""
    try:
        from services.meteo.realtime import adjust_for_sea
        cap, wadj = adjust_for_sea(_coerce_f(speed_kn), env)
    except Exception:
        cap, wadj = _coerce_f(speed_kn), {"energy": 1.0, "eta": 1.0}
    # ajustar pesos temporalmente
    orig_w = self.cfg.get("weights", {"energy":0.6,"eta":0.4}).copy()
    tmp_w = {"energy": orig_w["energy"]*wadj.get("energy",1.0),
             "eta":    orig_w["eta"]*wadj.get("eta",1.0)}
    # guardar y restaurar pesos en self.cfg para reusar choose_online
    old_cfg = dict(self.cfg)
    self.cfg["weights"] = tmp_w
    res = self.choose_online(capsule_id, routes, env, cap, battery_pct, _coerce_f(distance_nm))
    self.cfg = old_cfg
    res["sea_speed_cap"] = cap
    res["sea_weights"] = tmp_w
    return res



def choose_online_realtime_nogo(self, capsule_id, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm)):
    """
    Igual a choose_online_realtime pero filtrando/penalizando por No-Go vía adapter,
    sin duplicar reglas ni mantener políticas en este módulo.
    """
    try:
        from .nogo_adapter import NoGoAdapter
        ng = NoGoAdapter()
    except Exception:
        ng = None
    # Normalizar rutas en lista de segmentos para el simulador y tomar waypoints si vienen
    sim_routes = []
    waypoints = []
    for r in routes:
        segs = r if isinstance(r, list) else r.get("segments", [])
        if not segs and isinstance(r, dict) and r.get("waypoints"):
            # estimación heurística de dist_nm si sólo hay waypoints (compatibilidad)
            wps = r["waypoints"]; segs=[]
            for i in range(len(wps)-1):
                dx = abs(float(wps[i+1]["lon"]) - float(wps[i]["lon"]))
                dy = abs(float(wps[i+1]["lat"]) - float(wps[i]["lat"]))
                dist_nm = (dx*60.0 + dy*60.0)/2.0
                segs.append({"dist_nm": dist_nm})
        sim_routes.append(segs)
        wps = r.get("waypoints") if isinstance(r, dict) else []
        waypoints.append(wps)
    base = self.choose_online_realtime(capsule_id, sim_routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm))
    enriched = []
    for r in base["routes"]:
        idx = r["route_idx"]
        score = r["score"]
        penalty = 1.0
        hard = False
        if ng is not None:
            res = ng.score(waypoints[idx] or [])
            hard = bool(res.get("hard_violation", False))
            penalty = float(res.get("penalty", 1.0))
        if hard:
            continue
        rr = dict(r)
        rr["nogo_penalty"] = penalty
        rr["score"] = float(score * penalty)
        enriched.append(rr)
    if not enriched:
        # si todas quedan fuera, devolver mejor base pero marcando fallback
        best = min(base["routes"], key=lambda x: x["score"])
        best["nogo_penalty"] = 1.0
        return {"pick": best["route_idx"], "routes": base["routes"], "best": best, "nogo_fallback": True}
    best = min(enriched, key=lambda x: x["score"])
    return {"pick": best["route_idx"], "routes": enriched, "best": best, "nogo_fallback": False}


# === DRY wrapper zone (appended) ===
try:
    _ORIG_CHOOSE = choose
except Exception:
    _ORIG_CHOOSE = None
try:
    _ORIG_CWF = choose_with_feedback
except Exception:
    _ORIG_CWF = None
try:
    _ORIG_ONLINE = choose_online
except Exception:
    _ORIG_ONLINE = None
try:
    _ORIG_RT = choose_online_realtime
except Exception:
    _ORIG_RT = None
try:
    _ORIG_RT_NG = choose_online_realtime_nogo
except Exception:
    _ORIG_RT_NG = None

def _evaluate_routes_common(mode, capsule_id, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm)):
    """Punto único de delegación: centraliza el flujo y evita duplicidad.
    mode: base|feedback|online|realtime|realtime_nogo
    """
    if mode == "base" and _ORIG_CHOOSE:
        _raw = return _ORIG_CHOOSE(routes, env, _coerce_f(speed_kn)
    return _shape_cost_output(_raw), battery_pct, _coerce_f(distance_nm))
    if mode == "feedback" and _ORIG_CWF:
        _raw = return _ORIG_CWF(routes, env, _coerce_f(speed_kn)
    return _shape_cost_output(_raw), battery_pct, _coerce_f(distance_nm))
    if mode == "online" and _ORIG_ONLINE:
        _raw = return _ORIG_ONLINE(capsule_id, routes, env, _coerce_f(speed_kn)
    return _shape_cost_output(_raw), battery_pct, _coerce_f(distance_nm))
    if mode == "realtime" and _ORIG_RT:
        _raw = return _ORIG_RT(capsule_id, routes, env, _coerce_f(speed_kn)
    return _shape_cost_output(_raw), battery_pct, _coerce_f(distance_nm))
    if mode == "realtime_nogo" and _ORIG_RT_NG:
        _raw = return _ORIG_RT_NG(capsule_id, routes, env, _coerce_f(speed_kn)
    return _shape_cost_output(_raw), battery_pct, _coerce_f(distance_nm))
    # fallback: intentar la más completa disponible
    for fn in (_ORIG_RT_NG, _ORIG_RT, _ORIG_ONLINE, _ORIG_CWF, _ORIG_CHOOSE):
        if fn: 
            try:
                if fn in (_ORIG_ONLINE, _ORIG_RT, _ORIG_RT_NG):
                    return fn(capsule_id, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm))
                else:
                    return fn(routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm))
            except Exception:
                continue
    raise RuntimeError("No available choose* implementation found")

# Redefiniciones livianas que delegan en el punto único
def choose(routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm)):
    return _evaluate_routes_common("base", None, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm))

def choose_with_feedback(routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm)):
    return _evaluate_routes_common("feedback", None, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm))

def choose_online(capsule_id, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm)):
    return _evaluate_routes_common("online", capsule_id, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm))

def choose_online_realtime(capsule_id, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm)):
    return _evaluate_routes_common("realtime", capsule_id, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm))

def choose_online_realtime_nogo(capsule_id, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm)):
    return _evaluate_routes_common("realtime_nogo", capsule_id, routes, env, _coerce_f(speed_kn), battery_pct, _coerce_f(distance_nm))


def _coerce_f(x, default=0.0):
    try: return float(x)
    except Exception: return float(default)


def _ordered_breakdown(bd: dict):
    order = ("eta","energy","risk","weather","nogo")
    return {k: float(bd.get(k, 0.0)) for k in order}


def _compat_enrich(shaped: dict) -> dict:
    shaped = dict(shaped or {})
    # score alias
    try:
        shaped.setdefault("score", shaped.get("cost",{}).get("total", 0.0))
    except Exception:
        shaped.setdefault("score", 0.0)
    # breakdown synonyms
    bd = (shaped.get("cost") or {}).get("breakdown") or {}
    syn = {
        "no_go":"nogo","no-go":"nogo",
        "wind":"weather","wave":"weather","current":"weather",
        "eta_cost":"eta","energy_cost":"energy"
    }
    for k,v in list(bd.items()):
        nk = syn.get(k); 
        if nk and nk!=k:
            bd[nk] = float(bd.get(nk,0.0)) + float(v or 0.0)
    # order and copy back
    order = ("eta","energy","risk","weather","nogo")
    shaped["cost"]["breakdown"] = {k: float(bd.get(k,0.0)) for k in order}
    # rankings present
    shaped.setdefault("rankings", [])
    # rationale list
    r = shaped.get("rationale")
    if not isinstance(r, list):
        shaped["rationale"] = [str(r)] if r is not None else []
    # route_id string
    rid = shaped.get("route_id")
    shaped["route_id"] = str(rid) if rid is not None else "0"
    shaped=_compat_enrich(shaped)
    return shaped

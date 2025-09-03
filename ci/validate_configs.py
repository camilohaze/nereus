
#!/usr/bin/env python3
import sys, yaml, os

# Tipos básicos
TYPE_MAP = {
  "bool": bool, "int": int, "float": float, "number": (int,float),
  "str": str, "dict": dict, "list": list
}

SCHEMAS = {
 "data/configs/telemetry_sign.yaml": {
   "required": {"enabled": "bool", "keys": "list", "active_kid": "str", "exp_seconds": "int"},
 },
 "data/configs/realtime_sea.yaml": {
   "required": {"enabled": "bool", "speed_cap": "dict", "weights_adjust": "dict"},
   "sub": {
     "speed_cap": {"calm": "number", "moderate": "number", "rough": "number"},
     "weights_adjust": {"rough_energy_mul": "number", "rough_eta_mul": "number"}
   }
 },
 "data/configs/energy_planner.yaml": {
   "required": {"enabled": "bool", "horizon_days": "int", "time_step_h": "number", "profiles": "dict", "objective": "dict"},
 },
 "data/configs/eco_route.yaml": {
   "required": {"enabled": "bool", "weights": "dict", "battery_min_pct": "number"},
 },
 "data/configs/integrity_hmac.yaml": {
   "required": {"last_manifest_path": "str", "last_signature_path": "str"},
 },
 "data/configs/api_internal.yaml": {
   "required": {"observability": "dict"},
 },
 "data/configs/alerts.yaml": {
   "required": {"enabled": "bool", "key_health": "dict", "sink": "dict"},
 },
 "data/configs/key_health.yaml": {
   "required": {"enabled": "bool", "warn_age_h": "number", "crit_age_h": "number", "min_keys": "int"},
 },
 "data/configs/timestamper.yaml": {
   "required": {"enabled": "bool", "secret_b64url": "str", "chain_path": "str", "anchor": "str"},
 },
 "data/configs/energy_profiles.yaml": {
   "required": {"profiles": "dict", "calibration": "dict"},
 },
 "data/configs/energy_feedback.yaml": {
   "required": {"enabled": "bool", "window_samples": "int", "persist_path": "str", "adjustment_bounds": "dict"},
 },
}

def _type_ok(val, tname):
    t = TYPE_MAP.get(tname, None)
    if t is None: 
        return True
    if isinstance(t, tuple):
        return isinstance(val, t)
    return isinstance(val, t)

def validate(path, spec):
    y = yaml.safe_load(open(path,"r",encoding="utf-8"))
    if y is None:
        raise AssertionError("vacío")
    req = spec.get("required", {})
    for k, t in req.items():
        assert k in y, f"falta clave requerida: {k}"
        assert _type_ok(y[k], t), f"tipo inválido en {k} (esperado {t})"
    sub = spec.get("sub", {})
    for sect, keys in sub.items():
        if sect in y and isinstance(y[sect], dict):
            for sk, st in keys.items():
                assert sk in y[sect], f"falta {sect}.{sk}"
                assert _type_ok(y[sect][sk], st), f"tipo inválido en {sect}.{sk} (esperado {st})"
    return True

def main():
    ok = True
    for path, spec in SCHEMAS.items():
        if not os.path.exists(path):
            print(f"[CI][WARN] no existe {path}")
            continue
        try:
            validate(path, spec)
        except AssertionError as e:
            print(f"[CI][FAIL] {path} → {e}")
            ok = False
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()


# -- Sim Orchestrator (reglas anti-duplicidad) --
import os
unified = "data/configs/sim_orchestrator.yaml"
legacyA = "data/configs/sim_orchestrator_bridge.yml"
legacyB = "data/configs/sim_orchestrator_ros2.yml"
if not os.path.exists(unified):
    print("[CI][WARN] falta sim_orchestrator.yaml (se recomienda unificar)")
if os.path.exists(legacyA) and os.path.exists(legacyB):
    print("[CI][WARN] detectados archivos legacy de simulador duplicados; preferir 'sim_orchestrator.yaml' con 'mode'")

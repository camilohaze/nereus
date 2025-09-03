from __future__ import annotations


import time, json, pathlib, yaml, math, datetime as dt

POL = yaml.safe_load(pathlib.Path("data/configs/speed_policy.yaml").read_text(encoding="utf-8"))
RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
TARGET = RUNTIME/"target_speed.json"

def _is_night(ts: float|None=None)->bool:
    # Usa ventana solar si está disponible
    swp = pathlib.Path('data/runtime/solar_window.json')
    if swp.exists():
        try:
            from libs.energy.solar_window import is_night as _is_night_solar
            j = json.loads(swp.read_text(encoding='utf-8'))
            class _W: pass
            w=_W(); w.tz=j.get('tz','UTC'); w.sunrise=j.get('sunrise'); w.sunset=j.get('sunset')
            now = dt.datetime.fromtimestamp(ts or time.time(), tz=dt.timezone.utc)
            return _is_night_solar(now, w)
        except Exception:
            pass
    # Fallback heurístico
    t = dt.datetime.fromtimestamp(ts or time.time())
    h = t.hour
    return h>=19 or h<=6

def _read_latest_proximity()->float|None:
    # Lee último registro de telemetría local si existe (sensors.ndjson) para proximidad mínima
    p = pathlib.Path("logs/sensors.ndjson")
    if not p.exists(): return None
    try:
        with p.open("rb") as f:
            f.seek(-1024, 2)
            tail = f.readlines()[-10:]
        for line in reversed(tail):
            try:
                j = json.loads(line.decode("utf-8"))
                return j.get("sensors",{}).get("proximity_min_m")
            except: pass
    except: pass
    return None

def _read_energy_low()->bool:
    # Señal de energía baja publicada por energyd (si existe). Por defecto False.
    p = pathlib.Path("data/runtime/energy_state.json")
    if not p.exists(): return False
    try:
        j = json.loads(p.read_text(encoding="utf-8"))
        return bool(j.get("energy_low", False))
    except: return False

def compute_target()->float:
    v = float(POL.get("default_speed_kn", 1.5))
    v = max(float(POL.get("min_speed_kn", 0.8)), min(v, float(POL.get("max_speed_kn", 2.2))))

    if _is_night(): v *= float(POL.get("night_factor", 0.85))
    if _read_energy_low(): v = float(POL.get("low_energy_kn", 1.0))

    pm = _read_latest_proximity()
    if pm is not None and pm < 0.8: v *= float(POL.get("proximity_slowdown", 0.9))

    return round(max(float(POL.get("min_speed_kn",0.8)), min(v, float(POL.get("max_speed_kn",2.2)))), 2)

def run():
    print("[speed_controller] iniciado")
    while True:
        v = compute_target()
        TARGET.write_text(json.dumps({"ts": time.time(), "target_speed_kn": v}, ensure_ascii=False), encoding="utf-8")
        time.sleep(5)

if __name__ == "__main__":
    run()

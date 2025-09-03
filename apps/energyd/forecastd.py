from __future__ import annotations


import time, json, pathlib, datetime as dt, yaml
from libs.energy.solar_window import compute_window, guess_tz
from libs.energy.forecast import build_forecast

RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
OUT = RUNTIME/"irradiance_forecast.json"
SENS = pathlib.Path("logs/sensors.ndjson")
CONF = pathlib.Path("data/configs/energy.yaml")

def _read_last_gps():
    if not SENS.exists(): return None
    try:
        with SENS.open("rb") as f:
            try: f.seek(-4096, 2)
            except Exception: f.seek(0,0)
            lines = f.readlines()[-50:]
        for line in reversed(lines):
            try:
                j = json.loads(line.decode("utf-8"))
                gps = j.get("gps")
                if gps and "lat" in gps and "lon" in gps:
                    return float(gps["lat"]), float(gps["lon"])
            except Exception:
                pass
    except Exception:
        pass
    return None

def run():
    print("[forecastd] iniciado")
    cfg = yaml.safe_load(CONF.read_text(encoding="utf-8")) if CONF.exists() else {}
    power_wp = float(cfg.get("solar_power_wp", 270.0))
    while True:
        gps = _read_last_gps()
        if gps:
            lat, lon = gps
            try:
                tz = guess_tz(lat, lon, "UTC")
                fc = build_forecast(lat, lon, tz, power_wp)
                OUT.write_text(json.dumps(fc.__dict__, ensure_ascii=False, indent=2), encoding="utf-8")
            except Exception:
                pass
        time.sleep(1800)  # cada 30 min refresca

if __name__ == "__main__":
    run()

from __future__ import annotations


import time, json, pathlib, datetime as dt
from libs.energy.solar_window import compute_window, guess_tz

RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
OUT = RUNTIME/"solar_window.json"
# Fuente de GPS: último frame en logs/sensors.ndjson (inyectado por sensorsd)
SENS = pathlib.Path("logs/sensors.ndjson")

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
    last = None
    while True:
        gps = _read_last_gps()
        if gps:
            lat, lon = gps
            try:
                win = compute_window(lat, lon)
                if win:
                    d = {
                        "tz": win.tz,
                        "sunrise": win.sunrise,
                        "sunset": win.sunset,
                        "solar_noon": win.solar_noon,
                        "day_length_h": win.day_length_h,
                        "civil_twilight_start": win.civil_twilight_start,
                        "civil_twilight_end": win.civil_twilight_end,
                        "lat": lat, "lon": lon, "ts": time.time()
                    }
                    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
            except Exception:
                pass
        time.sleep(300)  # cada 5 min

if __name__ == "__main__":
    run()

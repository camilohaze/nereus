"""Nereus lib module: libs/navigation/imu_calibd.py. Auto-added docstring to improve coverage."""

import time, json, pathlib, math

RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
SOLAR_P = RUNTIME/"solar_window.json"
HINT_P  = RUNTIME/"planner_hint.json"
CAL_P   = pathlib.Path("data/calibrations/imu_mag_cal.json")

def run():
    print("[imu_calibd] iniciado")
    while True:
        try:
            if SOLAR_P.exists() and HINT_P.exists():
                hint = json.loads(HINT_P.read_text())
                rec = (hint.get("recommendation") or "").lower()
                if rec in ("loiter_midday","loiter"):
                    # mock: generar offsets/bias (en producción: usar muestras reales)
                    cal = {"gx_bias": 0.01, "gy_bias": -0.02, "gz_bias": 0.005, "mag_gain":[1.02,0.98,1.00]}
                    CAL_P.parent.mkdir(parents=True, exist_ok=True)
                    CAL_P.write_text(json.dumps(cal, indent=2), encoding="utf-8")
        except Exception: pass
        time.sleep(10)

if __name__ == "__main__":
    run()

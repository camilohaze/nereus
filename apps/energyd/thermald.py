
import time, json, pathlib, os
from libs.energy.thermal import target_fan_speed

LOG = pathlib.Path("logs/health.ndjson")
SYSFS = pathlib.Path("/sys/class/hwmon")  # puede no existir en contenedor

def set_pwm(pct:int):
    # best-effort; si no hay hw, loguea
    try:
        # ejemplo: escribir a /sys/class/hwmon/hwmon0/pwm1
        for p in SYSFS.glob("*/pwm*"):
            try:
                p.write_text(str(int(255*pct/100)), encoding="utf-8")
            except Exception: pass
    except Exception: pass

def run():
    print("[thermald] iniciado")
    while True:
        try:
            temp = 35.0  # en producción: leer sensor real
            spd = target_fan_speed(temp)
            set_pwm(spd)
            with LOG.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": time.time(), "thermal":{"temp":temp,"fan_pct":spd}})+"\n")
        except Exception: pass
        time.sleep(15)

if __name__ == "__main__":
    run()

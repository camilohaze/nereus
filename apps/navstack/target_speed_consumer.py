from __future__ import annotations


import time, json, pathlib, os, requests

RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
TARGET = RUNTIME/"target_speed.json"

def _apply_speed(v_kn: float):
    # Integración con autopiloto externo (si está configurado)
    url = os.environ.get("AUTOPILOT_URL","").strip()
    if not url:
        # Sin autopiloto, deja el valor en runtime (otro proceso lo puede leer)
        return
    try:
        requests.post(url, json={"target_speed_kn": v_kn}, timeout=2)
    except Exception:
        pass

def run():
    print("[navstack target] iniciado")
    last_ts=0
    while True:
        try:
            j = json.loads(TARGET.read_text(encoding="utf-8"))
            ts = j.get("ts",0); v = float(j.get("target_speed_kn",1.5))
            if ts != last_ts:
                _apply_speed(v); last_ts = ts
        except Exception:
            pass
        time.sleep(1)

if __name__ == "__main__":
    run()

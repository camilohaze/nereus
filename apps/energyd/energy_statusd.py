from __future__ import annotations


import time, json, pathlib

RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
FORECAST = RUNTIME/"irradiance_forecast.json"
HEALTH = RUNTIME/"panels_health.json"
OUT = RUNTIME/"energy_status.json"

def _band(exp_wh: float)->str:
    if exp_wh is None: return "UNKNOWN"
    if exp_wh < 500: return "LOW"
    if exp_wh > 900: return "HIGH"
    return "MEDIUM"

def run():
    print("[energy_statusd] iniciado")
    while True:
        try:
            exp = None; tz="UTC"
            if FORECAST.exists():
                jf = json.loads(FORECAST.read_text(encoding="utf-8"))
                exp = float(jf.get("expected_wh", 0.0)); tz = jf.get("tz","UTC")
            health = {}
            if HEALTH.exists():
                health = json.loads(HEALTH.read_text(encoding='utf-8'))
            # resumen de suciedad (max y promedio de fouling)
            fouls = []
            panels = []
            for k,v in sorted(health.items()):
                last = (v.get("last") or {})
                fs = float(last.get("fouling_score", 0.0))
                pmax = float(last.get("pmax", 0.0))
                vmpp = float(last.get("vmp", 0.0))
                panels.append({"id": k, "fouling": fs, "pmax": pmax, "vmp": vmpp})
                fouls.append(fs)
            fmax = max(fouls) if fouls else 0.0
            favg = sum(fouls)/len(fouls) if fouls else 0.0
            out = {
                "tz": tz,
                "expected_wh": exp,
                "band": _band(exp),
                "panels": panels,
                "fouling_max": fmax,
                "fouling_avg": favg,
                "ts": time.time()
            }
            OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass
        time.sleep(30)

if __name__ == "__main__":
    run()

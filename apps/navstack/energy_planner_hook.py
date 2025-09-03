from __future__ import annotations


import time, json, pathlib, yaml

RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
STATUS_P = RUNTIME/"energy_status.json"
HINT_P   = RUNTIME/"planner_hint.json"
CFG_P    = pathlib.Path("data/configs/energy.yaml")

def run():
    print("[energy_planner_hook] iniciado")
    last = None
    while True:
        try:
            if STATUS_P.exists():
                st = json.loads(STATUS_P.read_text(encoding='utf-8'))
                band = st.get("band","UNKNOWN")
                exp = st.get("expected_wh", None)
                cfg = yaml.safe_load(CFG_P.read_text(encoding='utf-8')) if CFG_P.exists() else {}
                strategy = (cfg.get("strategy","auto") or "auto").lower()
                hint = {"ts": time.time(), "strategy": strategy, "band": band, "expected_wh": exp}
                if strategy=="auto":
                    if band=="HIGH": hint["recommendation"]="sprint"
                    elif band=="LOW": hint["recommendation"]="loiter_midday"
                    else: hint["recommendation"]="cruise"
                elif strategy=="sprint":
                    hint["recommendation"]="sprint"
                elif strategy=="ahorro":
                    hint["recommendation"]="loiter_midday"
                HINT_P.write_text(json.dumps(hint, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass
        time.sleep(10)

if __name__ == "__main__":
    run()

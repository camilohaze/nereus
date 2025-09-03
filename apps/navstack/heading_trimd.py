
import time, json, pathlib
from libs.navigation.control.heading_trim import optimal_beta

RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
HINT = RUNTIME/"planner_hint.json"
CMD  = RUNTIME/"autopilot_cmd.json"

def run():
    print("[heading_trimd] iniciado")
    while True:
        try:
            cur = 0.2  # m/s lateral estimado (en prod: de corrientes/planner)
            v = 1.0    # m/s velocidad base
            beta = optimal_beta(cur, v)
            # publica trim como delta_heading
            cmd = {"ts": time.time(), "mode":"trim_heading", "delta_deg": beta}
            CMD.write_text(json.dumps(cmd, indent=2), encoding="utf-8")
        except Exception: pass
        time.sleep(10)

if __name__ == "__main__":
    run()

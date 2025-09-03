
import time, json, pathlib

RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
CMD = RUNTIME/"hydro_cmd.json"

def run():
    print("[antifoulingd] iniciado")
    k=0
    while True:
        try:
            # cada ~30 min manda micro-spin alternado (placeholder real -> comando)
            if k % 1800 == 0:
                CMD.write_text(json.dumps({"ts": time.time(), "cmd":"hydro_spin","rpm": 120,"duration_s": 8}), encoding="utf-8")
        except Exception: pass
        k += 5; time.sleep(5)

if __name__ == "__main__":
    run()

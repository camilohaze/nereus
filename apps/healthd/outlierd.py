
import time, json, pathlib
from libs.sensors.filters import hampel_filter

INP = pathlib.Path("logs/sensors.ndjson")
OUT = pathlib.Path("logs/sensors_clean.ndjson")

def run():
    print("[outlierd] iniciado")
    last_size=0
    while True:
        try:
            if INP.exists():
                sz = INP.stat().st_size
                if sz != last_size:
                    last_size = sz
                    with INP.open("rb") as f:
                        lines = f.readlines()[-2000:]
                    vals=[]; objs=[]
                    for ln in lines:
                        try:
                            j = json.loads(ln.decode("utf-8"))
                            if "imu" in j: 
                                vals.append(float(j["imu"].get("ax",0.0)))
                            objs.append(j)
                        except: continue
                    if vals:
                        cleaned = hampel_filter(vals, k=7, t0=3.0)
                        for i, j in enumerate(objs[-len(cleaned):]):
                            j.setdefault("_filters", {})["imu_ax_hampel"] = float(cleaned[i])
                    OUT.write_text("\n".join(json.dumps(o) for o in objs), encoding="utf-8")
        except Exception as e:
            pass
        time.sleep(3)

if __name__ == "__main__":
    run()

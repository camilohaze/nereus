
import time, json, pathlib
from libs.ml.rul_model import extract_features, estimate_rul

LOG = pathlib.Path("logs/sensors.ndjson")
OUT = pathlib.Path("logs/health.ndjson")

def run():
    print("[rul_evald] iniciado")
    while True:
        try:
            if LOG.exists():
                with LOG.open("rb") as f:
                    lines = f.readlines()[-4000:]
                ax=[]
                for ln in lines:
                    try:
                        j=json.loads(ln.decode("utf-8"))
                        if "imu" in j and "ax" in j["imu"]:
                            ax.append(float(j["imu"]["ax"]))
                    except: pass
                feat = extract_features(ax[-1024:])
                est = estimate_rul(feat)
                OUT.write_text(json.dumps({"ts": time.time(), "rul": est, "feat": feat}), encoding="utf-8")
        except Exception: pass
        time.sleep(10)

if __name__ == "__main__":
    run()

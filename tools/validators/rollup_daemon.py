
import time, json, pathlib, os, datetime
from tools.validators import smoke_rollup

INTERVAL = int(os.environ.get("ROLLUP_INTERVAL_SEC", "86400"))  # 24h por defecto
OUTDIR = pathlib.Path("docs/OPS/reports/rollup")
HIST = OUTDIR / "history"; HIST.mkdir(parents=True, exist_ok=True)  # guarda snapshots semanales

def iso_week_key(ts):
    dt = datetime.datetime.utcfromtimestamp(ts)
    y, w, _ = dt.isocalendar()
    return f"{int(y)}-W{int(w):02d}"

def month_key(ts):
    dt = datetime.datetime.utcfromtimestamp(ts)
    return f"{dt.year}-{dt.month:02d}"

def run_once():
    smoke_rollup.main()  # genera weekly_summary.json, endpoints_latency.csv, etc.
    p = OUTDIR/"weekly_summary.json"
    if not p.exists(): 
        return False
    j = json.loads(p.read_text(encoding="utf-8"))
    ts = float(j.get("generated_ts", time.time()))
    wk = iso_week_key(ts)
    # snapshot semanal
    (HIST/f"weekly_{wk}.json").write_text(json.dumps(j, indent=2), encoding="utf-8")
    # mensual: agrupar por mes
    month = month_key(ts)
    monthly_path = HIST/f"monthly_{month}.json"
    try:
        m = json.loads(monthly_path.read_text(encoding="utf-8")) if monthly_path.exists() else {"month": month, "weeks": []}
    except Exception:
        m = {"month": month, "weeks": []}
    # insertar/actualizar semana
    weeks = {w.get("week"): w for w in m.get("weeks", []) if isinstance(w, dict)}
    weeks[wk] = {"week": wk, "summary": j}
    m["weeks"] = sorted(weeks.values(), key=lambda x: x["week"])
    monthly_path.write_text(json.dumps(m, indent=2), encoding="utf-8")
    return True

def main():
    print("[rollup_daemon] iniciado; intervalo", INTERVAL, "s")
    while True:
        try:
            ok = run_once()
            print("[rollup_daemon] snapshot:", "ok" if ok else "sin weekly_summary")
        except Exception as e:
            print("[rollup_daemon] error:", e)
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()

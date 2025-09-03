
import time, json, pathlib, os
from datetime import datetime, timezone

from pathlib import Path
OUT_HTML = Path("docs/OPS/reports/smoke_latest.html")
OUT_JSON = Path("docs/OPS/reports/smoke_latest.json")
OUTBOX   = Path("data/runtime/reports/outbox"); OUTBOX.mkdir(parents=True, exist_ok=True)
ART_DIR = Path("docs/OPS/reports/artifacts"); ART_DIR.mkdir(parents=True, exist_ok=True)

HOST = os.environ.get("NEREUS_API_HOST", "http://api_gateway:8000")
REPORT_SERVICE_PROXY = os.getenv("REPORT_SERVICE_PROXY")
REPORT_SERVICE_URL = os.getenv("REPORT_SERVICE_URL", "http://report_service:8000")
API_URL = os.getenv("API_URL", "http://api_gateway:8000")
if REPORT_SERVICE_PROXY:
    REPORT_UPLOAD_URL = REPORT_SERVICE_PROXY.rstrip("/") + "/report/upload"
elif REPORT_SERVICE_URL:
    REPORT_UPLOAD_URL = REPORT_SERVICE_URL.rstrip("/") + "/report/upload"
else:
    REPORT_UPLOAD_URL = API_URL.rstrip("/") + "/reports/upload"
INTERVAL = int(os.environ.get("CRON_SMOKE_INTERVAL_SEC", "3600"))

def run_smoke():
    # Prueba mínima: docs, metrics, planner route
    import requests
    checks = []
    def chk(path, method="GET", body=None):
        try:
            fn = getattr(requests, method.lower())
            t0 = time.monotonic()
            r = fn(HOST+path, json=body, timeout=3)
            lat = (time.monotonic()-t0)*1000.0
            return {"path": path, "ok": r.ok, "status": r.status_code, "len": len(r.content), "lat_ms": round(lat,2)}
        except Exception as e:
            return {"path": path, "ok": False, "error": str(e)}
    checks.append(chk("/docs"))
    checks.append(chk("/metrics"))
    checks.append(chk("/planner/energy_routes","POST",{"route":[{"lat":6.24,"lon":-75.57},{"lat":6.3,"lon":-75.6}], "speed_kn":1.5}))
    ok = all(c.get("ok") for c in checks if isinstance(c, dict))
    lats = [c.get('lat_ms') for c in checks if isinstance(c, dict) and c.get('lat_ms') is not None]
    avg_lat = float(sum(lats)/len(lats)) if lats else None
    ts = datetime.now(timezone.utc).timestamp()
    html = "<html><body><h3>Nereus Smoke</h3><pre>"+json.dumps(checks, indent=2)+"</pre></body></html>"
    # SoC promedio (si hay logs)
    soc_avg = None
    try:
        telem = Path('logs/telem.ndjson')
        if telem.exists():
            lines = telem.read_text(encoding='utf-8', errors='ignore').strip().splitlines()[-4000:]
            vals=[]
            import json as _json
            for ln in lines:
                try:
                    j=_json.loads(ln)
                    e=j.get('energy') or {}
                    s=e.get('soc') or j.get('SoC') or j.get('soc')
                    if s is not None:
                        vals.append(float(s))
                except Exception:
                    pass
            if vals:
                soc_avg = sum(vals)/len(vals)
    except Exception:
        pass
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    OUT_JSON.write_text(json.dumps({"ts": ts, "ok": ok, "avg_latency_ms": avg_lat, "soc_avg": soc_avg, "checks": checks}, indent=2), encoding="utf-8")
    # artefacto CSV
    try:
        import csv
        csvp = ART_DIR / f"smoke_{int(ts)}.csv"
        with csvp.open('w', newline='', encoding='utf-8') as f:
            w=csv.writer(f); w.writerow(['path','status','ok','len','lat_ms'])
            for c in checks:
                w.writerow([c.get('path'), c.get('status'), c.get('ok'), c.get('len'), c.get('lat_ms')])
    except Exception: pass
    return ts, ok, checks, html, avg_lat, soc_avg

def try_upload(ts, ok, checks, html):
    import requests, yaml
    mission_id = "unknown"
    cfg_m = Path("data/configs/mission.yaml")
    if cfg_m.exists():
        try:
            mission = yaml.safe_load(cfg_m.read_text(encoding="utf-8"))
            mission_id = str(mission.get("id","unknown"))
        except Exception:
            pass
    data = {"mission_id": mission_id, "ts": ts, "summary": {"ok": ok, "n_checks": len(checks), "avg_latency_ms": avg_lat, "soc_avg": soc_avg}, "html": html}
    try:
        r = requests.post(REPORT_UPLOAD_URL, json=data, timeout=4)
        return r.ok
    except Exception:
        # encolar en outbox
        fn = OUTBOX / f"queued_{int(ts)}.json"
        fn.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return False

def retry_outbox():
    import requests, glob
    ok_all=True
    for fp in sorted(OUTBOX.glob("queued_*.json")):
        try:
            body = json.loads(fp.read_text(encoding="utf-8"))
            r = requests.post(REPORT_UPLOAD_URL, json=body, timeout=4)
            if r.ok:
                fp.unlink()
            else:
                ok_all=False
        except Exception:
            ok_all=False
    return ok_all

def main():
    print("[cron_smoke] iniciado; intervalo", INTERVAL, "s; host", HOST)
    while True:
        ts, ok, checks, html, avg_lat, soc_avg = run_smoke()
        sent = try_upload(ts, ok, checks, html)
        if not sent:
            print("[cron_smoke] reporte encolado (sin conectividad)")
        else:
            print("[cron_smoke] reporte enviado")
            retry_outbox()
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()

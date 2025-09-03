import os, sys, time, json
import requests

API_BASE = os.environ.get("API_BASE","http://api-gateway:8000").rstrip("/")
SERVICES = {
    "energyd": "http://energyd:9000",
    "navstack": "http://navstack:9100",
    "commsd": "http://commsd:9200",
    "route_planner_qgis": "http://route-planner-qgis:9300",
    "ml_inference": "http://ml-inference:9700",
    "report_service": "http://report-service:8088",
    "healthd": "http://healthd:9400",
}

def check(url):
    try:
        r = requests.get(url, timeout=3)
        return r.status_code, r.headers.get("content-type",""), r.text[:200]
    except Exception as e:
        return None, "", str(e)

def main():
    out = {"gateway": {}, "services": {}}
    for path in ["/health","/version","/docs"]:
        url = API_BASE + path
        out["gateway"][path] = check(url)
    for name, base in SERVICES.items():
        out["services"][name] = {
            "/health": check(base + "/health"),
            "/version": check(base + "/version")
        }
    print(json.dumps(out, indent=2))
    # non-zero exit if any mandatory health fails
    failures = []
    if out["gateway"]["/health"][0] != 200: failures.append("api-gateway")
    for n, res in out["services"].items():
        if res["/health"][0] not in (200, 204): failures.append(n)
    if failures:
        print("FAILED:", ", ".join(failures))
        sys.exit(1)
    print("SMOKE OK")
    return 0

if __name__ == "__main__":
    sys.exit(main())

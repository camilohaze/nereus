import sys, json, importlib, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

SERVICES = {
    "energyd": "apps.energyd.api:app",
    "navstack": "apps.navstack.api:app",
    "commsd": "apps.commsd.api:app",
    "api_gateway": "services.api_gateway.main:app",
    "route_planner_qgis": "services.route_planner_qgis.main:app",
    "ml_inference": "services.ml_inference.main:app",
    "report_service": "services.report_service.alert_receiver:app",
}

OUT = ROOT / "docs" / "API"
OUT.mkdir(parents=True, exist_ok=True)

summary = {}
for name, spec in SERVICES.items():
    mod, obj = spec.split(":")
    try:
        m = importlib.import_module(mod)
        app = getattr(m, obj)
        openapi = app.openapi()
        of = OUT / f"{name}.openapi.json"
        of.write_text(json.dumps(openapi, indent=2), encoding="utf-8")
    except Exception as e:
        summary[name] = {"error": str(e)}
        continue
    # Minimal checks
    required_paths = {
        "energyd": ["/state", "/mppt/allocate"],
        "navstack": ["/state", "/speed_policy/adjust"],
        "commsd": ["/ingest", "/heartbeat"],
        "api_gateway": ["/api/energy", "/api/nav/state", "/api/plan"],
        "route_planner_qgis": ["/plan"],
        "ml_inference": ["/anomaly/score"],
        "report_service": ["/alert"],
    }.get(name, [])
    missing = [p for p in required_paths if p not in openapi.get("paths", {})]
    summary[name] = {"file": str(of.relative_to(ROOT)), "missing": missing}

print(json.dumps(summary, indent=2))

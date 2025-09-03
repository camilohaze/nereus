import json, pathlib, sys
from openapi_spec_validator import validate_spec

ROOT = pathlib.Path(__file__).resolve().parents[2]
API = ROOT/"docs"/"API"
required = {
  "energyd.openapi.json": ["/state","/mppt/allocate"],
  "navstack.openapi.json": ["/state","/speed_policy/adjust"],
  "commsd.openapi.json": ["/ingest","/heartbeat"],
  "route_planner_qgis.openapi.json": ["/plan"],
  "ml_inference.openapi.json": ["/anomaly/score"],
  "report_service.openapi.json": ["/alert"],
}

missing = []
for fname, paths in required.items():
    p = API/fname
    if not p.exists():
        missing.append(f"{fname}: not generated")
        continue
    spec = json.loads(p.read_text(encoding="utf-8"))
    validate_spec(spec)  # schema validity
    for path in paths:
        if path not in spec.get("paths", {}):
            missing.append(f"{fname}: missing {path}")

if missing:
    raise SystemExit("OpenAPI contract errors:\n- " + "\n- ".join(missing))
print("OpenAPI contract OK")

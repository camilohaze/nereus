#!/usr/bin/env bash
    set -euo pipefail
    echo "[SMOKE] Validando estructura de apps y servicios..."
    python - <<'PY'
import importlib, pathlib, json
ROOT = pathlib.Path(__file__).resolve().parents[2]
apps = [p.name for p in (ROOT/'apps').iterdir() if p.is_dir()]
services = [p.name for p in (ROOT/'services').iterdir() if p.is_dir()]
# Import básico de paquetes
for name in apps:
    importlib.import_module(f"apps.{name}")
for name in services:
    importlib.import_module(f"services.{name}")
print(json.dumps({"apps": apps, "services": services}, indent=2))
PY
    echo "[SMOKE] OK"

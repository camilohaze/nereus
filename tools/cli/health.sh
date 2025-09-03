#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"
echo "[health] Probando endpoints clave (3s timeout)"
for u in   "http://localhost:8000/openapi.json"   "http://localhost:9000/metrics"   "http://localhost:9100/metrics"   "http://localhost:9200/metrics"   "http://localhost:9300/openapi.json"   "http://localhost:9700/openapi.json"   "http://localhost:8088/openapi.json"   "http://localhost:9090/-/ready"   "http://localhost:9093/-/ready"   "http://localhost:3000/login"   "http://localhost:3100/ready"   "http://localhost:9115" ; do
  echo -n " -> $u : "
  if curl -fsS --max-time 3 "$u" >/dev/null; then echo "OK"; else echo "FAIL"; fi
done

#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"
: "${TZ:=America/Bogota}"; export TZ
echo "[up-prod] Bringing up full PROD stack (detached)..."
docker compose -f deploy/compose.prod.yml up -d
docker compose -f deploy/compose.prod.yml ps

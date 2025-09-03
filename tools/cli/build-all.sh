#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"
: "${TZ:=America/Bogota}"; export TZ
echo "[build-all] Building DEV and PROD images..."
docker compose -f deploy/compose.dev.yml  build --no-cache --progress=plain
docker compose -f deploy/compose.prod.yml build --no-cache --progress=plain
echo "[build-all] Done."

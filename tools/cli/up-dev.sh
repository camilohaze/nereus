#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"
: "${TZ:=America/Bogota}"; export TZ
echo "[up-dev] Bringing up full DEV stack..."
docker compose -f deploy/compose.dev.yml up

#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"
ENVIRONMENT="${1:-dev}" # dev|prod
COMPOSE="deploy/compose.${ENVIRONMENT}.yml"
if [[ ! -f "$COMPOSE" ]]; then echo "[ps] compose no encontrado: $COMPOSE"; exit 1; fi
docker compose -f "$COMPOSE" ps

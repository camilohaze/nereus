#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"
SERVICE="${1:-}"
ENVIRONMENT="${2:-dev}" # dev|prod
if [[ -z "$SERVICE" ]]; then echo "Uso: $0 <servicio> [dev|prod]"; exit 1; fi
COMPOSE="deploy/compose.${ENVIRONMENT}.yml"
if [[ ! -f "$COMPOSE" ]]; then echo "[rebuild] compose no encontrado: $COMPOSE"; exit 1; fi
echo "[rebuild] Building $SERVICE ($ENVIRONMENT)..."
docker compose -f "$COMPOSE" build --no-cache --progress=plain "$SERVICE"
echo "[rebuild] Up $SERVICE..."
docker compose -f "$COMPOSE" up "$SERVICE"

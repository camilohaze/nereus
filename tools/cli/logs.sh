#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"
ENVIRONMENT="${ENV:-dev}" # dev|prod via ENV
SERVICE="${1:-}"
COMPOSE="deploy/compose.${ENVIRONMENT}.yml"
if [[ ! -f "$COMPOSE" ]]; then echo "[logs] compose no encontrado: $COMPOSE"; exit 1; fi
if [[ -z "$SERVICE" ]]; then
  echo "[logs] Mostrando logs de servicios clave (Ctrl+C para salir)"
  docker compose -f "$COMPOSE" logs -f api-gateway navstack energyd commsd route-planner-qgis ml-inference report-service
else
  docker compose -f "$COMPOSE" logs -f "$SERVICE"
fi

#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"
ENVIRONMENT="${1:-dev}" # dev|prod
COMPOSE="deploy/compose.${ENVIRONMENT}.yml"
if [[ ! -f "$COMPOSE" ]]; then echo "[down] compose no encontrado: $COMPOSE"; exit 1; fi
args=( -f "$COMPOSE" down )
if [[ "${REMOVE_VOLUMES:-0}" == "1" ]]; then args+=( -v ); fi
echo "[down] docker compose ${args[*]}"
docker compose "${args[@]}"

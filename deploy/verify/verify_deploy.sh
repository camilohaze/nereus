#!/usr/bin/env bash
set -euo pipefail
PORT="${1:-}"; DOMAIN="${DOMAIN:-localhost}"
INSECURE=""; URL="http://localhost:${PORT#--port }"
# Parse args
while [[ $# -gt 0 ]]; do
  case "$1" in
    --domain) DOMAIN="$2"; shift 2;;
    --port) URL="http://localhost:$2"; shift 2;;
    --insecure) INSECURE="--insecure"; shift;;
    *) shift;;
  esac
done

echo "[*] Verificando UI en $URL ..."
curl -fsSL "$URL" >/dev/null && echo "OK: UI responde /"
echo "[*] Verificando /api/health (si existe)..."
set +e
curl -fsSL "$URL/api/health" $INSECURE && echo "OK: /api/health" || echo "Aviso: /api/health no disponible"
set -e
echo "Listo."

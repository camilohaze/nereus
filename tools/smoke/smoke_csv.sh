
#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[[ -f "$HERE/.env" ]] && source "$HERE/.env"
: "${SIM_BRIDGE_API_KEY:=superkey}"
: "${BRIDGE_HOST:=http://localhost:18024}"
: "${ROS2_HOST:=http://localhost:18025}"
: "${EXPECT_ALLOW_CSV:=true}"

need() { command -v "$1" >/dev/null 2>&1 || { echo "Missing: $1"; exit 1; }; }
need curl; need jq

echo "==> Health"
curl -fsSL -H "X-API-Key: $SIM_BRIDGE_API_KEY" "$BRIDGE_HOST/health"  >/dev/null
curl -fsSL -H "X-API-Key: $SIM_BRIDGE_API_KEY" "$BRIDGE_HOST/ready"   >/dev/null
curl -fsSL -H "X-API-Key: $SIM_BRIDGE_API_KEY" "$ROS2_HOST/health"    >/dev/null || true

ALLOW=$(curl -fsSL -H "X-API-Key: $SIM_BRIDGE_API_KEY" "$BRIDGE_HOST/env" | jq -r '.ALLOW_CSV // "false"')
if [[ "$EXPECT_ALLOW_CSV" == "true" && "$ALLOW" != "true" ]]; then
  echo "Bridge ALLOW_CSV=$ALLOW (se esperaba true). Habilita ALLOW_CSV=true en el Bridge y reintenta."; exit 2
fi

echo "==> Submit (CSV)"
JOB_ID=$(curl -fsSL -X POST -H "X-API-Key: $SIM_BRIDGE_API_KEY" -H "Content-Type: application/json" --data @"$HERE/job_csv.json" "$BRIDGE_HOST/v1/jobs" | jq -r .id)
[[ -n "$JOB_ID" && "$JOB_ID" != "null" ]] || { echo "Create job failed"; exit 1; }
echo "JOB_ID=$JOB_ID"

echo "==> Wait"
STATE=""
for i in $(seq 1 240); do
  sleep 1
  STATE=$(curl -fsSL -H "X-API-Key: $SIM_BRIDGE_API_KEY" "$BRIDGE_HOST/v1/jobs/$JOB_ID" | jq -r .state)
  echo "  [$i] state=$STATE"
  [[ "$STATE" =~ ^(succeeded|failed|canceled)$ ]] && break || true
done
[[ "$STATE" == "succeeded" ]] || { echo "state=$STATE"; exit 1; }

echo "==> Export"
curl -fsSL -X POST -H "X-API-Key: $SIM_BRIDGE_API_KEY" "$BRIDGE_HOST/v1/jobs/$JOB_ID/export" >/dev/null

echo "==> Presign + download"
TOKEN=$(curl -fsSL -X POST -H "X-API-Key: $SIM_BRIDGE_API_KEY" "$BRIDGE_HOST/v1/jobs/$JOB_ID/artifact/track.csv/presign" | jq -r .token)
OUTDIR="$HERE/out/$JOB_ID"; mkdir -p "$OUTDIR"
curl -fsSL -H "X-API-Key: $SIM_BRIDGE_API_KEY" "$BRIDGE_HOST/v1/jobs/$JOB_ID/artifact/track.csv?token=$TOKEN" -o "$OUTDIR/track.csv"

echo "==> DONE: $OUTDIR/track.csv"

#!/usr/bin/env bash
set -euo pipefail
API_BASE="${API_BASE:-http://localhost:8000}"
echo "Smoke against API_BASE=${API_BASE}"
python3 tools/cli/smoke.py

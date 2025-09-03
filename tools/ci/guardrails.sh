#!/usr/bin/env bash
set -euo pipefail
echo "[GUARDRAILS] Checking route prefixes and libs purity..."
python tools/validators/check_route_prefixes.py
python tools/validators/check_libs_pure.py
echo "[GUARDRAILS] OK"

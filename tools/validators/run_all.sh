#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.."; pwd)
python3 tools/validators/config_lint.py data/configs/safety.yaml
echo "[OK] Linter de configs completado"

#!/usr/bin/env bash
set -euo pipefail

# Modo: report (default) o autofix
MODE="${1:-report}"

# Forzamos validación contra PyPI (si no hay red o pip no soporta 'index', no añade nada)
export DEP_SKIP_PYPI="${DEP_SKIP_PYPI:-0}"

run() {
  python3 tools/validators/depcheck.py "$@" | tee depcheck_report.json
}

if [[ "$MODE" == "autofix" ]]; then
  run --autofix
  echo "Autofix aplicado (solo paquetes confirmados en PyPI). Revisa depcheck_report.json"
else
  run
  echo "Reporte generado en depcheck_report.json (sin modificar requirements.txt)"
fi

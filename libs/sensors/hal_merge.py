"""Nereus lib module: libs/sensors/hal_merge.py. Auto-added docstring to improve coverage."""

import json, pathlib, time
from .hal_detect import enumerate_devices

CFG_FILE = pathlib.Path("data/configs/hw_map.json")
MANUAL_FILE = pathlib.Path("data/configs/hw_map.manual.json")

def merge()->dict:
    auto = enumerate_devices()
    manual = {}
    if MANUAL_FILE.exists():
        try:
            manual = json.loads(MANUAL_FILE.read_text(encoding='utf-8'))
        except Exception:
            manual = {}
    # Regla: si existe hw_map.json y es más reciente que manual, predomina auto
    ts_auto = CFG_FILE.stat().st_mtime if CFG_FILE.exists() else 0
    ts_manual = MANUAL_FILE.stat().st_mtime if MANUAL_FILE.exists() else 0
    base = auto if ts_auto >= ts_manual else manual
    # Manual puede forzar overrides específicos (ej. indices)
    merged = {**base, **manual}
    # Guardar fusión
    CFG_FILE.parent.mkdir(parents=True, exist_ok=True)
    CFG_FILE.write_text(json.dumps(merged, indent=2), encoding='utf-8')
    return merged

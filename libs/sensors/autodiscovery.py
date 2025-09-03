"""Nereus lib module: libs/sensors/autodiscovery.py. Auto-added docstring to improve coverage."""
import yaml
from pathlib import Path
from typing import Dict, Any

def load_sensors_config(path: str = "data/configs/sensors.yml") -> Dict[str, Any]:
    p = Path(path)
    if not p.exists():
        return {"sensors": []}
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {"sensors": []}

def choose_primary_backup(sconf: Dict[str, Any]) -> Dict[str, Any]:
    primaries = {}
    backups = {}
    for s in sconf.get("sensors", []):
        stype = s.get("type")
        role = s.get("role", "primary")
        if role == "primary" and stype not in primaries:
            primaries[stype] = s
        elif role == "backup" and stype not in backups:
            backups[stype] = s
    return {"primary": primaries, "backup": backups}

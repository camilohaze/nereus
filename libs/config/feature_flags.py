import json, os
from typing import Any, Dict
DEFAULT_FLAGS = {"AI_ENABLE_ACTIONS": False, "PLANNER_QGIS_PLUGIN": True}
def load_flags(path: str = "data/configs/feature_flags.json") -> Dict[str, Any]:
    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8") as f:
            return {**DEFAULT_FLAGS, **json.load(f)}
    return DEFAULT_FLAGS.copy()

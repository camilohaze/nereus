"""Configuration loader for the ROS2 simulation orchestrator service.

This loader favours retrieving configuration from a central
``sim_orchestrator_ros2`` section via ``libs.config.client.get_config``.
If that fails, it reads from the local YAML file.  Loaded values
override the defaults defined below.
"""

import yaml
from pathlib import Path

try:
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
    "http": {"host": "0.0.0.0", "port": 8060},
}


def load_config() -> dict:
    """Load the ROS2 simulation orchestrator configuration.

    Returns a merged configuration dictionary from the central store
    or local YAML file, falling back to ``DEFAULTS`` when none is
    available.
    """
    if get_config is not None:
        try:
            cfg = get_config("sim_orchestrator_ros2", DEFAULTS)  # type: ignore
            if cfg:
                merged = DEFAULTS.copy()
                for k, v in cfg.items():
                    if isinstance(v, dict) and isinstance(merged.get(k), dict):
                        tmp = merged[k].copy(); tmp.update(v); merged[k] = tmp
                    else:
                        merged[k] = v
                return merged
        except Exception:
            pass
    p = Path("data/configs/sim_orchestrator_ros2.yml")
    if not p.exists():
        return DEFAULTS
    try:
        d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        cfg = DEFAULTS.copy()
        for k, v in d.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                x = cfg[k].copy(); x.update(v); cfg[k] = x
            else:
                cfg[k] = v
        return cfg
    except Exception:
        return DEFAULTS

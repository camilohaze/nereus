"""Configuration loader for the multi-route planner service.

Attempts to retrieve configuration from a central ``route_planner_multi``
section via ``libs.config.client.get_config``.  If not available,
loads from the local YAML file ``route_planner_multi.yml``.  Merges
all values over the defaults defined below.
"""

import yaml
from pathlib import Path

try:
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
    "http": {"host": "0.0.0.0", "port": 8089},
}


def load_config() -> dict:
    """Load the multi-route planner configuration.

    Returns a dictionary of configuration parameters after merging
    central or local YAML values with the defaults.
    """
    # central config
    if get_config is not None:
        try:
            cfg = get_config("route_planner_multi", DEFAULTS)  # type: ignore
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
    # local YAML
    p = Path("data/configs/route_planner_multi.yml")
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

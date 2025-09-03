"""Configuration loader for the telemetry replay service.

This function attempts to obtain configuration from a central store
section named ``replay`` via ``libs.config.client.get_config``.  If
unavailable, the configuration is read from the local YAML file
``replay.yml``.  Any values are merged over the defaults defined
below.
"""

import yaml
from pathlib import Path

try:
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
    "http": {"host": "0.0.0.0", "port": 8080},
}


def load_config() -> dict:
    """Load the replay service configuration.

    Returns a configuration dictionary by merging defaults with
    central configuration or, failing that, with the local YAML.
    """
    if get_config is not None:
        try:
            cfg = get_config("replay", DEFAULTS)  # type: ignore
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
    p = Path("data/configs/replay.yml")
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

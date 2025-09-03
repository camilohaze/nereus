"""Configuration loader for the simulation orchestrator bridge.

This loader attempts to fetch a configuration section named
``sim_orchestrator_bridge`` from a central store via
``libs.config.client.get_config``.  If unavailable, it reads the
configuration from the local YAML file.  All loaded values are
merged on top of the defaults below.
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
    """Load the simulation orchestrator bridge configuration.

    Prefers the central configuration store and falls back to the
    YAML file if necessary.  Returns the merged configuration.
    """
    if get_config is not None:
        try:
            cfg = get_config("sim_orchestrator_bridge", DEFAULTS)  # type: ignore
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
    p = Path("data/configs/sim_orchestrator_bridge.yml")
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

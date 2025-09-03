"""Configuration loader for the derived metrics exporter service.

This module attempts to load configuration from a central
configuration section ``derived_metrics_exporter`` via
``libs.config.client.get_config``.  If unavailable, it falls back
to the local YAML file.  The final configuration is merged over
the defaults defined below.
"""

import yaml
from pathlib import Path

try:
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
    "http": {"host": "0.0.0.0", "port": 8072},
}


def load_config() -> dict:
    """Load the configuration for derived metrics exporter.

    The resolution order is:
    1. Attempt to fetch from the central configuration store.
    2. Fallback to reading the local YAML file.
    3. Finally, return the defaults.
    """
    # central config first
    if get_config is not None:
        try:
            cfg = get_config("derived_metrics_exporter", DEFAULTS)  # type: ignore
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
    p = Path("data/configs/derived_metrics_exporter.yml")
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

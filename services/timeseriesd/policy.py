"""Configuration loader for the time series daemon.

Attempts to obtain configuration from a central section
``timeseriesd`` via ``libs.config.client.get_config``.  If that fails,
reads the local YAML file ``timeseriesd.yml``.  Returns a merged
configuration dictionary.
"""

import yaml
from pathlib import Path

try:
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
    "http": {"host": "0.0.0.0", "port": 8091},
}


def load_config() -> dict:
    """Load the timeseries daemon configuration.

    Prefers values from the central configuration store and falls back
    to the local YAML file.  Merges any values over the defaults.
    """
    if get_config is not None:
        try:
            cfg = get_config("timeseriesd", DEFAULTS)  # type: ignore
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
    p = Path("data/configs/timeseriesd.yml")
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

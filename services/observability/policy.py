"""Configuration loader for the observability service.

This module attempts to obtain service configuration from a central
configuration store via ``libs.config.client.get_config``.  If that
fails or the section is missing, it falls back to reading the local
YAML file ``observability.yml``.  The resulting configuration is
merged with sensible defaults.
"""

import yaml
from pathlib import Path

try:
    # Optional dependency; will be None during static analysis or
    # in minimal environments.  When present, this function is used
    # to retrieve a central configuration section.
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

# Default configuration values for the observability service.
DEFAULTS = {
    "http": {"host": "0.0.0.0", "port": 8079},
}


def load_config() -> dict:
    """Load the observability service configuration.

    Returns a dictionary containing the effective configuration.  The
    resolution order is:

    1. Try to retrieve a central ``observability`` section via
       ``get_config`` (if available).  Merge any returned values with
       ``DEFAULTS``.
    2. If the central section is unavailable or empty, read from the
       local YAML file ``data/configs/observability.yml``.  Merge its
       contents with ``DEFAULTS``.
    3. If both mechanisms fail, return ``DEFAULTS``.
    """
    # Attempt to load from central configuration
    if get_config is not None:
        try:
            cfg = get_config("observability", DEFAULTS)  # type: ignore
            if cfg:
                merged = DEFAULTS.copy()
                for k, v in cfg.items():
                    if isinstance(v, dict) and isinstance(merged.get(k), dict):
                        tmp = merged[k].copy(); tmp.update(v); merged[k] = tmp
                    else:
                        merged[k] = v
                return merged
        except Exception:
            # ignore errors and fall back to local file
            pass
    # Fallback: read from local YAML file
    p = Path("data/configs/observability.yml")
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

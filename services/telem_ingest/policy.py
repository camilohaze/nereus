"""Configuration loader for the telemetry ingestion service.

This function prefers retrieving configuration from a central
``telem_ingest`` section via ``libs.config.client.get_config``.  If
unavailable, it reads from the YAML file ``telem_ingest.yml``.
Loaded values override the defaults defined below.
"""

import yaml
from pathlib import Path

try:
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
    "http": {"host": "0.0.0.0", "port": 8083},
    "storage": {"path": "data/runtime/telem_store"},
    "mqtt": {"enabled": False, "url": "", "topic": "nereus/telem/#"},
}


def load_config() -> dict:
    """Load the telemetry ingestion configuration.

    Returns a merged configuration dictionary, combining defaults
    with any values from the central store or local YAML file.
    """
    if get_config is not None:
        try:
            cfg = get_config("telem_ingest", DEFAULTS)  # type: ignore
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
    p = Path("data/configs/telem_ingest.yml")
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

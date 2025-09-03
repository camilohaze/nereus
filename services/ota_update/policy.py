from libs.observability.exporter import export_trace

export_trace(f"Servicio activo: ota_update")

"""Configuration loader for the OTA update service.

This module first attempts to fetch configuration from a central
``ota_update`` section via ``libs.config.client.get_config``.  If
unavailable, it falls back to reading the local ``ota_update.yml``
file.  Any loaded values are merged over sensible defaults.
"""

import yaml
from pathlib import Path

try:
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

# Default configuration values for the OTA update service.
DEFAULTS = {
    "http": {"host": "0.0.0.0", "port": 8087},
    "storage": {"root": "data/ota"},
    "policy": {"require_idle": True, "verify_sha256": True},
    "sources": {"manifest_url": "", "download_timeout_s": 120},
}


def load_config() -> dict:
    """Load the OTA update service configuration.

    Attempts to merge configuration from a central store with
    ``DEFAULTS``.  If unavailable, falls back to the YAML file
    ``data/configs/ota_update.yml``.  Returns a dictionary of
    effective configuration values.
    """
    # 1. Try central configuration
    if get_config is not None:
        try:
            cfg = get_config("ota_update", DEFAULTS)  # type: ignore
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
    # 2. Fallback to local YAML file
    p = Path("data/configs/ota_update.yml")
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

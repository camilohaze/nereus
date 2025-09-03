from libs.observability.exporter import export_trace

export_trace(f"Servicio activo: hil")

"""Configuration loader for the hardware-in-the-loop (HIL) service.

This loader first checks for a central configuration section named
``hil`` via ``libs.config.client.get_config``.  If none exists, it
falls back to the local YAML file.  The loaded values override
``DEFAULTS`` defined below.
"""

import yaml
from pathlib import Path

try:
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
    "http": {"host": "0.0.0.0", "port": 8077},
}


def load_config() -> dict:
    """Load the HIL service configuration.

    Returns the configuration merged over the defaults.  Prefers
    values from the central store and falls back to the local YAML
    file.
    """
    if get_config is not None:
        try:
            cfg = get_config("hil", DEFAULTS)  # type: ignore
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
    p = Path("data/configs/hil.yml")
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

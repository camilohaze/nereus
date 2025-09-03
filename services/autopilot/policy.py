from libs.observability.exporter import export_trace

export_trace(f"Servicio activo: autopilot")

import yaml
from pathlib import Path

try:
    # Optional import of the central configuration client.  If the
    # client is not available (e.g. during unit tests), fallback to
    # reading the local YAML file as before.
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
  "http":{"host":"0.0.0.0","port":8085},
  "report":{"interval_sec":1},
  # control.max_speed_kn define el número de nudos necesarios para
  # alcanzar throttle=1.0.  Si se omite, se asumirá 8.0 en el código
  # del autopiloto.
  "control":{"max_rudder_deg":35,"max_throttle":1.0,"max_speed_kn":8.0}
}
def load_config():
    """Load the autopilot configuration.

    This function first attempts to load the configuration section
    ``"autopilot"`` from the central configuration client.  If
    ``libs.config.client`` is unavailable or does not return a
    configuration, it falls back to reading ``data/configs/autopilot.yml``
    and merging it with ``DEFAULTS``.
    """
    # Try central configuration store
    if get_config is not None:
        try:
            cfg = get_config("autopilot", DEFAULTS)  # type: ignore
            if cfg:
                merged = DEFAULTS.copy()
                for k, v in cfg.items():
                    if isinstance(v, dict) and isinstance(merged.get(k), dict):
                        tmp = merged[k].copy(); tmp.update(v); merged[k] = tmp
                    else:
                        merged[k] = v
                return merged
        except Exception:
            # Fall back if client errors
            pass
    # Fallback to local YAML
    p = Path("data/configs/autopilot.yml")
    if not p.exists():
        return DEFAULTS
    try:
        d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        cfg = DEFAULTS.copy()
        for k,v in d.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                x = cfg[k].copy(); x.update(v); cfg[k]=x
            else:
                cfg[k]=v
        return cfg
    except Exception:
        return DEFAULTS

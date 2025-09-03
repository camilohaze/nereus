import yaml
from pathlib import Path

try:
    # Intentar importar el cliente de configuración central.  Si no
    # está disponible (por ejemplo en entornos de prueba), se ignora
    # y se continúa utilizando el YAML local.
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
  "battery":{"capacity_wh":5000,"soc_reserve_pct":20},
  "mppt":{"count":6,"per_panel_w_max":50},
  "report":{"interval_sec":1},
  "http":{"enabled":True,"host":"0.0.0.0","port":8081}
}

def load_config():
    """Load the configuration for the energy daemon.

    This function first attempts to retrieve a configuration section
    named ``energyd`` from the central configuration client.  If this
    retrieval succeeds and returns a dictionary, the values are
    shallow‑merged over ``DEFAULTS``.  If the central store is
    unavailable or does not contain the section, the legacy
    ``data/configs/energyd.yml`` file is read and merged with the
    defaults.  Any exception during remote loading is silently
    ignored in favour of the local file.
    """
    # Try central configuration first
    if get_config is not None:
        try:
            cfg = get_config("energyd", DEFAULTS)  # type: ignore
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
    # Fallback to local YAML
    p = Path("data/configs/energyd.yml")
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

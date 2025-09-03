from libs.observability.exporter import export_trace

export_trace(f"Servicio activo: api_gateway")

import yaml
from pathlib import Path

try:
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
  "http":{"host":"0.0.0.0","port":8080},
  "security":{"require_auth": False},
  "routes":{"enable_commands": True, "enable_status": True, "enable_routes": True},
  "paths":{"controller_cmd_file":"data/runtime/controller_cmd.json"}
}
def load_config():
    """Load the API Gateway configuration.

    Tries to fetch the ``api_gateway`` section from a central config
    store before reading the local YAML file as fallback.
    """
    if get_config is not None:
        try:
            cfg = get_config("api_gateway", DEFAULTS)  # type: ignore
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
    p = Path("data/configs/api_gateway.yml")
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

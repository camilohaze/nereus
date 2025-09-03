import yaml
from pathlib import Path

try:
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
  "http": {"host":"0.0.0.0","port":8083}
}
def load_config():
    """Load configuration for sensors daemon.

    Prioritises a central configuration section named ``sensorsd``.
    If not present, reads the YAML file as a fallback.
    """
    if get_config is not None:
        try:
            cfg = get_config("sensorsd", DEFAULTS)  # type: ignore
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
    p = Path("data/configs/sensorsd.yml")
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

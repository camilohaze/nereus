import yaml
from pathlib import Path

DEFAULTS = {
  "http": {"host":"0.0.0.0","port":8084}
}
def load_config():
    p = Path("data/configs/vision_markersd.yml")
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

"""Configuration loader for the QGIS-based route planner service.

Prefers a central ``route_planner_qgis`` section accessed via
``libs.config.client.get_config``.  If unavailable, it falls back
to reading ``route_planner_qgis.yml`` from ``data/configs``.

The loaded configuration is merged over ``DEFAULTS`` below.
"""

import yaml
from pathlib import Path

try:
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
    "maps": {
        "root": "data/maps",
        "no_go_file": "no_go_zones.json",
        "currents_file": "currents.json",
    },
    "planner": {
        "max_alternatives": 5,
        "cruise_speed_kn": 4.0,
        "safety_depth_m": 20,
        "waypoint_step_nm": 5,
        "buffer_nm": 0.3,
    },
}


def load_config() -> dict:
    """Load the QGIS route planner configuration.

    Returns a dictionary of configuration values merged over defaults
    using the central store or local YAML file as the source.
    """
    if get_config is not None:
        try:
            cfg = get_config("route_planner_qgis", DEFAULTS)  # type: ignore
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
    p = Path("data/configs/route_planner_qgis.yml")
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

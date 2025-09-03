"""Nereus lib module: libs/navigation/colregs_rules.py. Auto-added docstring to improve coverage."""

import json, pathlib
from .colregs_zones import ColregsZones

DEFAULTS = {
  "colregs": {"max_kn": 4.0, "starboard_bias": 1.0},
  "port_area": {"max_kn": 3.0, "starboard_bias": 2.0},
  "traffic_sep": {"max_kn": 4.5, "starboard_bias": 1.5}
}

class ColregsPolicy:
    def __init__(self, zones_path='data/ocean/colregs_zones.geojson', policy_path='data/ocean/colregs_policy.json'):
        self.zones = ColregsZones(zones_path)
        self.policy_path = pathlib.Path(policy_path)
        self.policy = DEFAULTS
        if self.policy_path.exists():
            try:
                self.policy = {**DEFAULTS, **json.loads(self.policy_path.read_text(encoding='utf-8'))}
            except Exception:
                self.policy = DEFAULTS
    def for_point(self, x:float, y:float)->dict:
        rule = self.zones.rule_for(x,y)
        return self.policy.get(rule, DEFAULTS["colregs"])

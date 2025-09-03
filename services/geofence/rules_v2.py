import os, yaml, datetime
from dataclasses import dataclass
CFG_PATH = os.environ.get("GEOFENCE_RULES_CFG", "data/configs/geofence_rules.yaml")
@dataclass
class GeoDecision:
    zone: object
    max_speed_kn: object
    action: object
class GeoRulesV2:
    def __init__(self, cfg_path=CFG_PATH):
        self.cfg_path = cfg_path; self.cfg = {}; self.load()
    def load(self):
        with open(self.cfg_path, "r", encoding="utf-8") as f:
            self.cfg = yaml.safe_load(f) or {}
    def _in_window(self, now_hhmm:str, window:str)->bool:
        start,end = window.split("-")
        if start<=end: return start<=now_hhmm<=end
        # ventana nocturna cruzando medianoche
        return now_hhmm>=start or now_hhmm<=end
    def decide(self, lat:float, lon:float, now:datetime.datetime|None=None) -> GeoDecision:
        now = now or datetime.datetime.utcnow(); hhmm = now.strftime("%H:%M")
        for z in self.cfg.get("zones", []):
            for rule in z.get("rules", []):
                if self._in_window(hhmm, rule.get("window","00:00-23:59")):
                    if rule.get("action")=="avoid":
                        return GeoDecision(z["name"], 0.0, "avoid")
                    if "max_speed_kn" in rule:
                        return GeoDecision(z["name"], float(rule["max_speed_kn"]), "limit")
        d = self.cfg.get("defaults", {}).get("outside_zones", {})
        return GeoDecision(None, d.get("max_speed_kn"), None)

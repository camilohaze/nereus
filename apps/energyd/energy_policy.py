import os, yaml, time, threading
from dataclasses import dataclass

CFG_PATH = os.environ.get("ENERGY_POLICY_CFG", "data/configs/energy_policies.yaml")

@dataclass
class PolicyDecision:
    profile: str
    speed_kn: float
    sensors_allow: list
    comms_priority: list
    regen_target: object

class EnergyPolicyManager:
    def __init__(self, cfg_path: str = CFG_PATH):
        self.cfg_path = cfg_path
        self.cfg = {}
        self.load()

    def load(self):
        with open(self.cfg_path, "r", encoding="utf-8") as f:
            self.cfg = yaml.safe_load(f) or {}

    def decide(self, battery_pct: float, solar_low: bool):
        profiles = self.cfg.get("profiles", {})
        profile = "cruise"
        for rule in self.cfg.get("switch_policy", {}).get("battery_pct", []):
            if "lte" in rule and battery_pct <= rule["lte"]:
                profile = rule["profile"]; break
            if "gt" in rule and battery_pct > rule["gt"]:
                profile = rule["profile"]
        if solar_low:
            for rule in self.cfg.get("switch_policy", {}).get("solar_forecast", []):
                if rule.get("low"):
                    profile = rule["profile"]
        p = profiles.get(profile, {})
        return PolicyDecision(
            profile=profile,
            speed_kn=float(p.get("speed_kn", 9.5)),
            sensors_allow=list(p.get("sensors_allow", [])),
            comms_priority=list(p.get("comms_priority", [])),
            regen_target=p.get("regen_target", "auto"),
        )

    def run_daemon(self, read_ctx, publish_ctx, interval_s: int = 10):
        while True:
            try:
                battery = float(read_ctx("battery_pct"))
                solar_low = bool(read_ctx("solar_low"))
                d = self.decide(battery, solar_low)
                publish_ctx("energy/target_state", {
                    "profile": d.profile, "speed_kn": d.speed_kn,
                    "sensors_allow": d.sensors_allow, "comms_priority": d.comms_priority,
                    "regen_target": d.regen_target,
                })
            except Exception as e:
                publish_ctx("observability/logs", {"lvl":"error","src":"EAMO","msg":str(e)})
            time.sleep(interval_s)

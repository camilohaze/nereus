
import yaml, collections
CFG = "data/configs/fail_silent.yaml"
class FailSilentGuard:
    def __init__(self, cfg_path=CFG):
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8"))
        self.counters = collections.Counter()
        self.flush_every = int(self.cfg.get("report",{}).get("flush_every",10))
        self._op = 0
    def allow_output(self, component:str, sensor_fault:bool, geofence_violation:bool)->bool:
        deny = False
        sub = self.cfg.get("navstack", {})
        if sensor_fault and sub.get("on_sensor_fault", True):
            deny = True; self.counters["sensor_fault"] += 1
        if geofence_violation and sub.get("on_geofence_violation", True):
            deny = True; self.counters["geofence_violation"] += 1
        self._op += 1
        return not deny
    def report(self)->dict:
        return dict(self.counters)

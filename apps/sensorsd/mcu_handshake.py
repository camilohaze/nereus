
import json, yaml
CFG = "data/configs/mcu_caps.yaml"
class MCUHandshake:
    def __init__(self, cfg_path=CFG):
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8"))
    def negotiate(self, caps: dict) -> dict:
        out = dict(self.cfg.get("default", {}))
        for bus, o in (self.cfg.get("overrides") or {}).items():
            if caps.get(bus):
                out.update(o)
        return out

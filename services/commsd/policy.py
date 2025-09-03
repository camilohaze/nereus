import os, yaml, zlib
CFG_PATH = os.environ.get("COMMS_POLICY_CFG", "data/configs/comms_policy.yaml")
class CommsPolicy:
    def __init__(self, cfg_path=CFG_PATH):
        self.cfg_path = cfg_path; self.cfg = {}; self.load()
    def load(self):
        with open(self.cfg_path, "r", encoding="utf-8") as f:
            self.cfg = yaml.safe_load(f) or {}
    def choose_link(self) -> str:
        for link in self.cfg.get("links_order", []):
            return link
        return "lte"
    def apply(self, topic:str, payload:bytes, cls:str="telemetry") -> dict:
        prio = self.cfg.get("priorities", {}).get(cls, {"qos":"normal","retry":1,"compress":True})
        data = zlib.compress(payload, 6) if prio.get("compress", True) else payload
        bundle = {"link": self.choose_link(),"qos": prio["qos"],"retry": prio["retry"],"topic": topic,"payload": data}
        if self.cfg.get("dtn",{}).get("enabled"):
            bundle.update({"dtn": True, "bundle_size_kb": self.cfg["dtn"].get("bundle_size_kb",256),"max_delay_s": self.cfg["dtn"].get("max_delay_s",600)})
        return bundle

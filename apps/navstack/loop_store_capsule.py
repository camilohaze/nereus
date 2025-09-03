
import os, yaml
from .loop_store import LoopStore

CFG = "data/configs/slam_loop.yaml"
CAPSULES_MAP = "data/configs/capsule_map.yaml"

class CapsuleLoopStore:
    def __init__(self, cfg_path=CFG, capsule_map=CAPSULES_MAP):
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8"))
        try:
            self.cmap = yaml.safe_load(open(capsule_map,"r",encoding="utf-8"))
        except Exception:
            self.cmap = {}
        self.template = self.cfg.get("path_template","data/slam/{capsule}/loop_db.json")
        self.window   = int(self.cfg.get("window", 200))

    def _path_for(self, capsule_id:str)->str:
        return self.template.format(capsule=capsule_id)

    def store_for(self, capsule_id:str)->LoopStore:
        path = self._path_for(capsule_id)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        ls = LoopStore(path, self.window)
        ls.load()
        return ls

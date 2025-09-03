from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[2]

# [AUTO] YAML loader seguro
import yaml as _y
def _yaml(path):
    try:
        return _y.safe_load(open(path,"r",encoding="utf-8")) or {}
    except FileNotFoundError:
        return {}
    except Exception:
        return {}


import time, yaml, collections

CFG = (BASE_DIR / "data/configs/telemetry_qos.yaml")

class QoSPolicy:
    def __init__(self, cfg_path=CFG):
        self.cfg = _yaml(cfg_path,"r",encoding="utf-8")) or {}
        self.enabled = bool(self.cfg.get("enabled", True))
        pr = self.cfg.get("priorities", {})
        self.classes = {t: set(pr.get(t, [])) for t in ("critical","normal","bulk")}
        lim = self.cfg.get("limits", {})
        self.limits = {"critical": int(lim.get("critical_mps", 20)),
                       "normal":   int(lim.get("normal_mps", 8)),
                       "bulk":     int(lim.get("bulk_mps", 2))}
        ds = self.cfg.get("downsampling", {})
        self.downsampling = {"normal": int(ds.get("normal", 2)),
                             "bulk":   int(ds.get("bulk", 5))}
        self._bucket = collections.defaultdict(int)
        self._window_end = time.monotonic() + 1.0

    def _class_for(self, topic:str)->str:
        for cls, topics in self.classes.items():
            if any(topic.startswith(t) for t in topics):
                return cls
        return "normal"

    def should_send(self, topic:str)->bool:
        if not self.enabled:
            return True
        now = time.monotonic()
        if now >= self._window_end:
            self._bucket.clear(); self._window_end = now + 1.0
        cls = self._class_for(topic)
        # mps limit
        self._bucket[cls] += 1
        if self._bucket[cls] > self.limits[cls]:
            return False
        # downsampling para clases no críticas
        if cls in ("normal","bulk"):
            N = self.downsampling[cls]
            return (self._bucket[cls] % N) == 0
        return True

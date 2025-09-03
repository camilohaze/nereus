
import yaml, os
CFG = "data/configs/link_adapt.yaml"

class LinkAdapt:
    def __init__(self, cfg_path=CFG):
        self.cfg = yaml.safe_load(open(cfg_path, "r", encoding="utf-8"))
    def profile_for_snr(self, snr_db: float) -> dict:
        thr = self.cfg.get("snr_db_thresholds", {})
        # Selecciona el mayor rango cuyo min <= snr_db
        best = None; best_min = -1e9
        for name, spec in thr.items():
            m = float(spec.get("min", -1e9))
            if snr_db >= m and m >= best_min:
                best = spec; best_min = m
        if not best:
            return self.cfg.get("defaults", {"fec":{"k":4,"r":1},"retry":2})
        return {"fec": best.get("fec", {"k":4,"r":1}), "retry": best.get("retry",2)}

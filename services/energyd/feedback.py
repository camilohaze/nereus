
import json, os, yaml, collections

CFG = "data/configs/energy_feedback.yaml"

class EnergyFeedback:
    def __init__(self, cfg_path=CFG):
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8"))
        self.path = self.cfg.get("persist_path","data/energy/feedback_state.json")
        self.win  = int(self.cfg.get("window_samples",300))
        self.bounds = self.cfg.get("adjustment_bounds", {"min":0.7,"max":1.3})
        self.samples = collections.deque(maxlen=self.win)
        self._load()

    def _load(self):
        if os.path.exists(self.path):
            try:
                st = json.load(open(self.path,"r",encoding="utf-8"))
                self.samples = collections.deque(st.get("samples", []), maxlen=self.win)
            except Exception:
                pass

    def _save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        json.dump({"samples": list(self.samples)}, open(self.path,"w",encoding="utf-8"), ensure_ascii=False, indent=2)

    def update(self, predicted_energy_unit: float, measured_energy_unit: float):
        """Agregar muestra de comparación (predicho vs medido)."""
        delta = 0.0
        try:
            pe = float(predicted_energy_unit)
            me = float(measured_energy_unit)
            if pe <= 0: return
            delta = me/pe
        except Exception:
            return
        self.samples.append(delta)
        self._save()

    def factor(self)->float:
        if not self.samples:
            return 1.0
        avg = sum(self.samples)/len(self.samples)
        mn, mx = float(self.bounds.get("min",0.7)), float(self.bounds.get("max",1.3))
        return max(mn, min(mx, avg))

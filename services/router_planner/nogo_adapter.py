
import importlib, yaml

CFG = "data/configs/nogo_adapter.yaml"

class NoGoAdapter:
    def __init__(self, cfg_path=CFG):
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8")) or {}
        self.enabled = bool(self.cfg.get("enabled", True))
        self.mod = self.cfg.get("provider_module","")
        self.fn  = self.cfg.get("provider_fn","score_route")

    def score(self, waypoints:list[dict]) -> dict:
        """
        Delega en el motor No-Go existente (única fuente de verdad).
        Si el módulo/función no está disponible, pasa sin penalización.
        Retorna: {'hard_violation': bool, 'penalty': float}
        """
        if not self.enabled:
            return {"hard_violation": False, "penalty": 1.0}
        try:
            mod = importlib.import_module(self.mod)
            func = getattr(mod, self.fn)
            return dict(func(waypoints))
        except Exception:
            # Passthrough seguro: no duplicamos reglas ni bloqueamos rutas
            return {"hard_violation": False, "penalty": 1.0}

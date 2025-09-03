
class Calibrator:
    def __init__(self, cfg: dict): self.cfg = cfg or {}
    def apply(self, key: str, raw: float) -> float:
        s = (self.cfg.get("sensors") or {}).get(key, {})
        val = (raw + float(s.get("offset",0.0))) * float(s.get("scale",1.0))
        max_abs = s.get("max_abs")
        if max_abs is not None:
            if abs(val) > float(max_abs): 
                # clamp como protección
                val = max(-float(max_abs), min(float(max_abs), val))
        return val

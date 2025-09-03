
import yaml
CFG = "data/configs/regen_pid.yaml"
class ThermalGuard:
    def __init__(self, cfg_path=CFG):
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8"))
    def allow_regen(self, t_motor_c: float) -> bool:
        return t_motor_c <= float(self.cfg.get("t_motor_max_c", 90.0))

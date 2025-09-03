
import json, os, yaml

CFG = "data/configs/energy_profiles.yaml"

class ProfileCalibrator:
    def __init__(self, cfg_path=CFG):
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8"))
        self.base = self.cfg.get("profiles", {})
        self.cconf= self.cfg.get("calibration", {})
        self.path = self.cconf.get("persist_path", "data/energy/profiles_state.json")
        self.bounds = self.cconf.get("bounds", {})
        self.lr   = float(self.cconf.get("learning_rate", 0.15))
        self.state= self._load()

    def _load(self):
        if os.path.exists(self.path):
            try: return json.load(open(self.path,"r",encoding="utf-8"))
            except Exception: return {}
        return {}

    def _save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        json.dump(self.state, open(self.path,"w",encoding="utf-8"), ensure_ascii=False, indent=2)

    def get_profiles_for(self, capsule_id:str)->dict:
        """Devuelve perfiles base aplicando overrides persistidos para la cápsula."""
        overrides = (self.state.get("capsules", {}).get(capsule_id) or {})
        out = {}
        for name, p in self.base.items():
            spd = float(p.get("speed_kn", 7.0))
            ec  = float(p.get("energy_coef", 1.0))
            ov  = overrides.get(name) or {}
            spd = float(ov.get("speed_kn", spd))
            ec  = float(ov.get("energy_coef", ec))
            out[name] = {"speed_kn": spd, "energy_coef": ec}
        return out

    def update_from_sample(self, capsule_id:str, profile_name:str, predicted_energy_unit:float, measured_energy_unit:float):
        """Actualiza coeficientes en función del error relativo (medido/predicho)."""
        if not self.cconf.get("enabled", True): return
        try:
            pe = float(predicted_energy_unit); me = float(measured_energy_unit)
            if pe <= 0: return
            ratio = me/pe
        except Exception:
            return
        # Ajuste multiplicativo sobre energy_coef
        caps = self.state.setdefault("capsules", {})
        profs = caps.setdefault(capsule_id, {})
        cur = profs.setdefault(profile_name, {})
        base_profiles = self.base
        base = base_profiles.get(profile_name, {})
        cur_ec = float(cur.get("energy_coef", base.get("energy_coef",1.0)))
        # descenso suave hacia ratio (>=1 => sube consumo)
        new_ec = (1.0 - self.lr)*cur_ec + self.lr*(cur_ec*ratio)
        # clamp
        bnd = self.bounds.get("energy_coef", {"min":0.6,"max":1.4})
        new_ec = max(float(bnd.get("min",0.6)), min(float(bnd.get("max",1.4)), new_ec))
        cur["energy_coef"] = new_ec
        profs[profile_name] = cur
        caps[capsule_id] = profs
        self.state["capsules"] = caps
        self._save()

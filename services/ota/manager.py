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


import os, json, shutil, yaml
from services.observability.selfcheck import snapshot as _self_snapshot

CFG = (BASE_DIR / "data/configs/ota.yaml")

class OTAManager:
    def __init__(self, cfg_path=CFG):
        self.cfg = _yaml(cfg_path,"r",encoding="utf-8")) or {}
        self.enabled = bool(self.cfg.get("enabled", True))
        self.paths = self.cfg.get("paths", {})
        self.policy = self.cfg.get("policy", {})
        self.state_path = self.paths.get("meta","data/ota/ota_state.json")
        self.state = self._load_state()

    def _load_state(self):
        if os.path.exists(self.state_path):
            try: return json.load(open(self.state_path,"r",encoding="utf-8"))
            except Exception: pass
        return {"active": self.cfg.get("banks",{}).get("active","A"), "last_ok": self.cfg.get("banks",{}).get("last_ok","A")}

    def _save_state(self):
        os.makedirs(os.path.dirname(self.state_path), exist_ok=True)
        json.dump(self.state, open(self.state_path,"w",encoding="utf-8"), ensure_ascii=False, indent=2)

    def status(self):
        return {"enabled": self.enabled, "active": self.state.get("active"), "last_ok": self.state.get("last_ok")}

    def stage(self, bank: str, artifact_dir: str):
        """Copia artefactos a un banco inactivo."""
        if not self.enabled: return {"ok": False, "reason": "disabled"}
        bank = bank.upper()
        if bank not in ("A","B"): return {"ok": False, "reason": "invalid_bank"}
        dest = self.paths.get(f"bank{bank}", f"data/ota/bank{bank}")
        if os.path.exists(dest): shutil.rmtree(dest)
        shutil.copytree(artifact_dir, dest)
        return {"ok": True, "staged": dest}

    def activate(self, bank: str):
        """Marca un banco como activo. La conmutación efectiva ocurre tras self-check OK."""
        if not self.enabled: return {"ok": False, "reason": "disabled"}
        bank = bank.upper()
        if bank not in ("A","B"): return {"ok": False, "reason": "invalid_bank"}
        self.state["active"] = bank
        self._save_state()
        return {"ok": True, "pending_validation": True, "active": bank}

    def validate_post_boot(self):
        """Se llama tras reinicio/despliegue. Si selfcheck falla, rollback a last_ok."""
        if not self.enabled: return {"ok": False, "reason": "disabled"}
        if self.policy.get("require_selfcheck_ok", True):
            sc = _self_snapshot()
            if not sc or not sc.get("ok", True):
                if self.policy.get("rollback_on_fail", True):
                    self.state["active"] = self.state.get("last_ok", "A")
                    self._save_state()
                    return {"ok": False, "rolled_back": True, "active": self.state["active"]}
                return {"ok": False, "rolled_back": False}
        # selfcheck ok → actualizar last_ok
        self.state["last_ok"] = self.state.get("active", "A")
        self._save_state()
        return {"ok": True, "active": self.state["active"], "last_ok": self.state["last_ok"]}

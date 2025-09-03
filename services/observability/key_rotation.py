
import json, os, time, yaml

CFG = "data/configs/telemetry_sign.yaml"

class KeyRotation:
    def __init__(self, cfg_path=CFG):
        self.cfg_path = cfg_path
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8"))
        self.rot = self.cfg.get("rotation", {})
        self.state_path = self.rot.get("state_path", "data/security/key_rotation_state.json")

    def _load_state(self):
        if os.path.exists(self.state_path):
            try: return json.load(open(self.state_path,"r",encoding="utf-8"))
            except Exception: return {}
        return {}

    def _save_state(self, st):
        os.makedirs(os.path.dirname(self.state_path), exist_ok=True)
        json.dump(st, open(self.state_path,"w",encoding="utf-8"), indent=2, ensure_ascii=False)

    def maybe_rotate(self, now=None) -> dict:
        if not self.rot.get("enabled", True):
            return {"rotated": False, "reason": "disabled"}
        now = int(now or time.time())
        period = int(self.rot.get("rotate_every_hours", 168))*3600
        st = self._load_state()
        last = int(st.get("last_ts", 0))
        if (now - last) < period:
            return {"rotated": False, "reason": "period_not_elapsed", "seconds_to_go": period - (now - last)}
        cfg = yaml.safe_load(open(self.cfg_path,"r",encoding="utf-8")) or {}
        order = [kid for kid in self.rot.get("order", []) if kid]
        if not order:
            return {"rotated": False, "reason": "no_order"}
        cur = cfg.get("active_kid", order[0])
        try:
            idx = (order.index(cur) + 1) % len(order)
        except ValueError:
            idx = 0
        nxt = order[idx]
        # historial de KIDs válidos en gracia
        grace_h = int(self.rot.get("fleet_grace_hours", 336))
        history = st.get("history", [])
        history = [h for h in history if (now - h.get("ts",0)) < grace_h*3600]
        history.append({"kid": cur, "ts": now})
        st["history"] = history
        cfg["active_kid"] = nxt
        yaml.safe_dump(cfg, open(self.cfg_path,"w",encoding="utf-8"), sort_keys=False, allow_unicode=True)
        st["last_ts"] = now
        st["active_kid"] = nxt
        self._save_state(st)
        return {"rotated": True, "new_kid": nxt, "ts": now, "grace_list": [h["kid"] for h in history]}

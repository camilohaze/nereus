from __future__ import annotations

"""Nereus lib module: libs/security/key_rotationd.py. Auto-added docstring to improve coverage."""

import time, pathlib, json, requests, yaml, os

STATE = pathlib.Path("data/keys/rotation_state.json")
CFG_P = pathlib.Path("data/configs/security.yaml")

def _load_cfg()->dict:
    return yaml.safe_load(CFG_P.read_text(encoding="utf-8"))

def _save_state(obj: dict):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

def run():
    print("[key_rotationd] iniciado")
    st = {"last_rotate_ts": 0.0}
    if STATE.exists():
        try: st = json.loads(STATE.read_text(encoding="utf-8"))
        except: pass
    while True:
        cfg = _load_cfg()
        days = int(cfg.get("e2e",{}).get("rotate_days", 90))
        admin = (cfg.get("admin") or {}).get("token","")
        host = (cfg.get("tls_client") or {}).get("proxy_host") or (cfg.get("transport") or {}).get("proxy_host") or "localhost"
        base = f"https://{host}"
        now = time.time()
        due = (now - float(st.get("last_rotate_ts",0))) >= (days*86400 - 60)  # margen 1 min
        if admin and due:
            try:
                r = requests.post(f"{base}/security/keys/rotate", headers={"admin_token": admin}, timeout=5, verify=(cfg.get("tls_client",{}).get("ca_cert") or True))
                if r.ok:
                    st["last_rotate_ts"]= now
                    _save_state(st)
                    print("[key_rotationd] rotación realizada", r.json())
            except Exception as e:
                print("[key_rotationd] error rotando:", e)
        time.sleep(3600)  # 1h
if __name__ == "__main__":
    run()

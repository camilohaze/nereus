
import json, yaml, time, os

TEL = "data/configs/telemetry_sign.yaml"
STATE = "data/security/key_rotation_state.json"
CFG = "data/configs/key_health.yaml"

def key_health(now=None)->dict:
    cfg  = yaml.safe_load(open(CFG,"r",encoding="utf-8"))
    tel  = yaml.safe_load(open(TEL,"r",encoding="utf-8"))
    st   = json.load(open(STATE,"r",encoding="utf-8")) if os.path.exists(STATE) else {}
    now  = int(now or time.time())
    last = int(st.get("last_ts", now))
    age_h = (now - last)/3600.0
    keys = tel.get("keys", [])
    min_keys = int(cfg.get("min_keys", 2))
    warn_age = float(cfg.get("warn_age_h", 240))
    crit_age = float(cfg.get("crit_age_h", 720))
    grace_h  = float(tel.get("rotation",{}).get("fleet_grace_hours", 0))
    # Evaluación
    status = "OK"; alarms = []
    if len(keys) < min_keys:
        status = "WARN"; alarms.append("keys_below_min")
    if age_h >= crit_age:
        status = "CRIT"; alarms.append("active_kid_too_old")
    elif age_h >= warn_age:
        status = "WARN"; alarms.append("active_kid_old")
    # gracia: si queda poco tiempo y hay history, avisar
    hist = st.get("history", [])
    if grace_h > 0 and hist:
        # considerar más reciente del history como 'prev_kid'
        rem = grace_h - ((now - int(hist[-1].get("ts", now)))/3600.0)
        if rem <= float(yaml.safe_load(open(CFG,"r",encoding="utf-8")).get("grace_warn_h",72)):
            alarms.append("grace_window_expiring")
            status = "WARN" if status=="OK" else status
    return {"status": status, "age_h": round(age_h,1), "keys_count": len(keys), "alarms": alarms, "active_kid": tel.get("active_kid")}

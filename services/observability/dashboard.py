
import os, json, yaml, time
def integrity_dashboard():
    cfg = yaml.safe_load(open("data/configs/integrity_hmac.yaml","r",encoding="utf-8"))
    last_m = cfg.get("last_manifest_path","data/integrity/last_manifest.json")
    last_s = cfg.get("last_signature_path","data/integrity/last_signature.txt")
    exists = os.path.exists(last_m) and os.path.exists(last_s)
    res = {"integrity": {"baseline_exists": exists, "last_manifest_path": last_m, "last_signature_path": last_s}}
    if exists:
        try:
            m = json.load(open(last_m,"r",encoding="utf-8"))
            res["integrity"]["last_ts"] = m.get("ts")
            res["integrity"]["items"] = len(m.get("items",[]))
        except Exception:
            res["integrity"]["error"] = "manifest_read_error"
    # seguridad/keys
    tel = yaml.safe_load(open("data/configs/telemetry_sign.yaml","r",encoding="utf-8"))
    res["security"] = {"active_kid": tel.get("active_kid"), "rotation": tel.get("rotation",{})}
    try:
        st = json.load(open("data/security/key_rotation_state.json","r",encoding="utf-8"))
        res["security"]["last_rotation_ts"] = st.get("last_ts")
        res["security"]["grace_kids"] = [h.get("kid") for h in st.get("history",[])]
    except Exception:
        res["security"]["grace_kids"] = []
    return res

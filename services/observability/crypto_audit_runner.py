
import os, json, time, yaml
from .crypto_audit import build_manifest, sign_manifest, verify_manifest, compare_manifests

CFG = "data/configs/integrity_hmac.yaml"

def run_once(root="."):
    cfg = yaml.safe_load(open(CFG,"r",encoding="utf-8"))
    paths = cfg.get("include_paths", [])
    last_m = cfg.get("last_manifest_path", "data/integrity/last_manifest.json")
    last_s = cfg.get("last_signature_path", "data/integrity/last_signature.txt")
    secret = cfg.get("secret_b64url")
    os.makedirs(os.path.dirname(last_m), exist_ok=True)
    now_m = build_manifest(root, paths)
    sig = sign_manifest(now_m, secret)
    # comparar si existe previo
    if os.path.exists(last_m) and os.path.exists(last_s):
        old_m = json.load(open(last_m,"r",encoding="utf-8"))
        old_s = open(last_s,"r",encoding="utf-8").read().strip()
        ok = verify_manifest(old_m, old_s, secret)
        diff = compare_manifests(old_m, now_m)
    else:
        ok, diff = True, {"added":[i["path"] for i in now_m.get("items",[])], "removed":[], "changed":[]}
    # guardar nuevo baseline
    json.dump(now_m, open(last_m,"w",encoding="utf-8"), ensure_ascii=False, indent=2)
    open(last_s,"w",encoding="utf-8").write(sig)
    return {"prev_signature_ok": ok, "diff": diff, "saved": True}

from libs.security.hmac_utils import hmac_sha256
from libs.security.crypto_utils import b64url_decode as _b64url_decode

import os, json, time, hashlib, base64, hmac, yaml, difflib

CFG = "data/configs/config_ledger.yaml"





def _sha(path):
    import hashlib
    b = open(path,"rb").read()
    return hashlib.sha256(b).hexdigest()

def _list_cfg(root):
    out=[]
    for r,_,fs in os.walk(root):
        for f in fs:
            if f.endswith((".yaml",".yml",".json")):
                out.append(os.path.join(r,f))
    return sorted(out)

def _load_snapshot(p):
    if os.path.exists(p):
        try: return json.load(open(p,"r",encoding="utf-8"))
        except Exception: return {}
    return {}

def _save_snapshot(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(data, open(p,"w",encoding="utf-8"), ensure_ascii=False, indent=2)

def _append_ledger(ledger_path, rec, key):
    os.makedirs(os.path.dirname(ledger_path), exist_ok=True)
    raw = json.dumps(rec, separators=(",",":"), sort_keys=True).encode()
    sig = hmac_sha256(raw, cfg.get('secret_b64url',''))
    line = {"rec": rec, "sig": sig}
    with open(ledger_path,"a",encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False)+"\n")

def scan_and_record():
    cfg = yaml.safe_load(open(CFG,"r",encoding="utf-8"))
    if not cfg.get("enabled", True): 
        return {"ok": False, "reason":"disabled"}
    key = _b64url_decode(cfg.get("secret_b64url",""))
    root = cfg.get("root_dir","data/configs")
    snap_p = cfg.get("snapshot_path","data/configs/.ledger/snapshot.json")
    ledger_p= cfg.get("ledger_path","data/configs/.ledger/ledger.jsonl")
    prev = _load_snapshot(snap_p)
    cur = {}
    changes = []
    for p in _list_cfg(root):
        h = _sha(p)
        cur[p] = h
        if prev.get(p) != h:
            # preparar diff si ambos existen y son texto
            diff = ""
            if p in prev:
                try:
                    a = open(p,"r",encoding="utf-8").read().splitlines(keepends=False)
                    # buscar versión anterior (no mantenemos contenidos previos; solo registramos hash)
                    # por simplicidad, guardar solo h nuevo; auditoría profunda via VCS
                except Exception:
                    pass
            rec = {"ts": int(time.time()), "path": p, "hash": h}
            _append_ledger(ledger_p, rec, key)
            changes.append(rec)
    # detectar eliminados
    for p in prev:
        if p not in cur:
            rec = {"ts": int(time.time()), "path": p, "hash": None, "deleted": True}
            _append_ledger(ledger_p, rec, key)
            changes.append(rec)
    _save_snapshot(snap_p, cur)
    return {"ok": True, "changes": len(changes)}

def verify_ledger():
    cfg = yaml.safe_load(open(CFG,"r",encoding="utf-8"))
    key = _b64url_decode(cfg.get("secret_b64url",""))
    ledger_p= cfg.get("ledger_path","data/configs/.ledger/ledger.jsonl")
    ok = True; count=0
    if not os.path.exists(ledger_p):
        return {"ok": True, "count": 0}
    for line in open(ledger_p,"r",encoding="utf-8"):
        try:
            obj = json.loads(line)
            raw = json.dumps(obj["rec"], separators=(",",":"), sort_keys=True).encode()
            mac = hmac.new(key, raw, hashlib.sha256).digest()
            sig = base64.urlsafe_b64decode(obj["sig"] + "="*((4-len(obj["sig"])%4)%4))
            if mac != sig:
                ok = False
            count += 1
        except Exception:
            ok = False
    return {"ok": ok, "count": count}
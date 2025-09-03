from libs.security.hmac_utils import hmac_sha256
from libs.security.crypto_utils import b64url_decode as _b64url_decode

import time, json, base64, hmac, hashlib, os, yaml

CFG = "data/configs/timestamper.yaml"





def _h(data: bytes)->str:
    return hashlib.sha256(data).hexdigest()

def stamp(anchor_bytes: bytes, now:int=None)->dict:
    cfg = yaml.safe_load(open(CFG,"r",encoding="utf-8"))
    if not cfg.get("enabled", True):
        return {"ok": False, "error": "disabled"}
    key = _b64url_decode(cfg.get("secret_b64url",""))
    chain = cfg.get("chain_path","data/integrity/secure_chain.log")
    now = int(now or time.time())
    prev = b""
    if os.path.exists(chain):
        try:
            last = open(chain,"rb").read().splitlines()[-1]
            prev = last.split(b"|")[-1]  # prev_hmac
        except Exception:
            prev = b""
    # registro = ts|anchor_sha256|prev_hmac|hmac
    anchor_sha = _h(anchor_bytes).encode()
    base = f"{now}|".encode() + anchor_sha + b"|" + prev
    mac  = hmac.new(key, base, hashlib.sha256).digest()
    rec  = base + b"|" + base64.urlsafe_b64encode(mac).rstrip(b'=')
    os.makedirs(os.path.dirname(chain), exist_ok=True)
    with open(chain,"ab") as f:
        f.write(rec+b"\n")
    return {"ok": True, "ts": now, "anchor_sha256": anchor_sha.decode()}

def stamp_manifest_signature(sig_path="data/integrity/last_signature.txt"):
    try:
        sig = open(sig_path,"rb").read().strip()
    except Exception:
        sig = b"EMPTY"
    return stamp(sig)






def rotate_if_needed():
    """Rota `secure_chain.log` si excede `rotation.max_lines`, mueve a archive y actualiza índice firmado."""
    cfg = yaml.safe_load(open(CFG,"r",encoding="utf-8"))
    chain = cfg.get("chain_path","data/integrity/secure_chain.log")
    rot   = cfg.get("rotation", {"max_lines":5000, "archive_dir":"data/integrity/archive"})
    maxl  = int(rot.get("max_lines", 5000))
    arch  = rot.get("archive_dir","data/integrity/archive")
    if not os.path.exists(chain):
        return {"rotated": False, "reason": "no_chain"}
    with open(chain,"rb") as f:
        lines = f.read().splitlines()
    if len(lines) < maxl:
        return {"rotated": False, "reason": "below_threshold", "lines": len(lines), "threshold": maxl}
    ts = int(time.time())
    os.makedirs(arch, exist_ok=True)
    target = os.path.join(arch, f"chain-{ts}.log")
    os.replace(chain, target)
    # crear nuevo vacío
    open(chain,"wb").close()
    # actualizar índice firmado
    idxp = cfg.get("backup_index","data/integrity/archive/index.json")
    idx = []
    if os.path.exists(idxp):
        try: idx = json.load(open(idxp,"r",encoding="utf-8"))
        except Exception: idx = []
    idx.append({"ts": ts, "path": target})
    json.dump(idx, open(idxp,"w",encoding="utf-8"), ensure_ascii=False, indent=2)
    # firmar índice con el mismo secreto
    key = _b64url_decode(cfg.get("secret_b64url",""))
    raw = json.dumps(idx, separators=(",",":"), sort_keys=True).encode()
    mac = hmac.new(key, raw, hashlib.sha256).digest()
    sig = hmac_sha256(json.dumps(idx, separators=(",",":"), sort_keys=True).encode(), cfg.get("secret_b64url",""))
    open(idxp+".sig","w",encoding="utf-8").write(sig)
    return {"rotated": True, "archive_path": target, "index": idxp, "index_sig": sigp}
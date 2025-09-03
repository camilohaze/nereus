from libs.security.crypto_utils import b64url_decode as _b64url_decode

import os, json, hashlib, base64, yaml, time

CFG = "data/configs/integrity_hmac.yaml"





def file_sha256(path:str)->str:
    h = hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def build_manifest(root:str, include_paths:list[str])->dict:
    items = []
    for rel in include_paths:
        base = os.path.join(root, rel)
        if not os.path.exists(base): continue
        for r, _, fs in os.walk(base):
            for fn in fs:
                p = os.path.join(r, fn)
                try:
                    items.append({"path": os.path.relpath(p, root).replace("\\","/"),
                                  "sha256": file_sha256(p)})
                except Exception:
                    pass
    items.sort(key=lambda x: x["path"])
    return {"ts": int(time.time()), "items": items}

def sign_manifest(manifest:dict, secret_b64url:str)->str:
    import hmac, hashlib, json
    key = _b64url_decode(secret_b64url)
    data = json.dumps(manifest, separators=(",",":"), sort_keys=True).encode()
    sig = hmac.new(key, data, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(sig).decode().rstrip('=')

def verify_manifest(manifest:dict, signature:str, secret_b64url:str)->bool:
    expect = sign_manifest(manifest, secret_b64url)
    return signature == expect

def compare_manifests(old:dict, new:dict)->dict:
    A = {i["path"]: i["sha256"] for i in (old.get("items") or [])}
    B = {i["path"]: i["sha256"] for i in (new.get("items") or [])}
    added   = [p for p in B.keys() - A.keys()]
    removed = [p for p in A.keys() - B.keys()]
    changed = [p for p in A.keys() & B.keys() if A[p] != B[p]]
    return {"added": sorted(added), "removed": sorted(removed), "changed": sorted(changed)}
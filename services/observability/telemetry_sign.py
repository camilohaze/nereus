from libs.security.crypto_utils import b64url_decode as _b64url_decode

import time, json, base64, hmac, hashlib, yaml, os

CFG = "data/configs/telemetry_sign.yaml"
STATE = "data/security/key_rotation_state.json"

def _b64url_encode(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip('=')




def _key_for_kid(cfg, kid):
    for k in cfg.get("keys", []):
        if k.get("kid")==kid:
            return _b64url_decode(k["secret_b64url"])
    return None

def sign(topic:str, payload:bytes, now:int=None)->dict:
    cfg = yaml.safe_load(open(CFG,"r",encoding="utf-8"))
    keys = cfg.get("keys", [])
    active = cfg.get("active_kid", keys[0]["kid"] if keys else "k0")
    key = _key_for_kid(cfg, active)
    now = int(now or time.time())
    msg = {"t": topic, "p": _b64url_encode(payload), "ts": now, "kid": active}
    data = json.dumps(msg, separators=(",",":"), sort_keys=True).encode()
    sig  = hmac.new(key, data, hashlib.sha256).digest()
    msg["sig"] = _b64url_encode(sig)
    return msg

def _grace_kids(now:int)->list[str]:
    try:
        st = json.load(open(STATE,"r",encoding="utf-8"))
    except Exception:
        return []
    grace = []
    for h in st.get("history", []):
        # ventana de gracia está implícita en cómo limpiamos history al rotar
        grace.append(h.get("kid"))
    return grace

def verify(envelope:dict)->tuple[bool, bytes]:
    cfg = yaml.safe_load(open(CFG,"r",encoding="utf-8"))
    kid = envelope.get("kid","")
    candidates = [kid] + _grace_kids(int(time.time()))
    # probar clave del KID activo y las de gracia
    tried = set()
    for k in candidates:
        if not k or k in tried: 
            continue
        tried.add(k)
        key = _key_for_kid(cfg, k)
        if key is None:
            continue
        msg = {kk: envelope[kk] for kk in ("t","p","ts","kid") if kk in envelope}
        data = json.dumps(msg, separators=(",",":"), sort_keys=True).encode()
        exp = hmac.new(key, data, hashlib.sha256).digest()
        if _b64url_encode(exp) == envelope.get("sig",""):
            # validar expiración
            if abs(int(time.time()) - int(envelope["ts"])) > int(cfg.get("exp_seconds",60)):
                return False, b""
            # OK
            return True, _b64url_decode(envelope["p"])
    return False, b""
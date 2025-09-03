from __future__ import annotations

"""Nereus lib module: libs/logging/hmac_sig.py. Auto-added docstring to improve coverage."""

import hmac, hashlib, json, os, time

SECRET = os.environ.get('NEREUS_HMAC_KEY','default-secret-not-safe')

def sign(payload: dict)->str:
    s = json.dumps(payload, sort_keys=True, separators=(',',':')).encode('utf-8')
    return hmac.new(SECRET.encode('utf-8'), s, hashlib.sha256).hexdigest()

def verify(payload: dict, signature: str)->bool:
    try:
        s2 = sign(payload)
        return hmac.compare_digest(s2, signature)
    except Exception:
        return False

from libs.security.crypto_utils import b64url_decode as _b64url_decode
import json, time, hmac, hashlib, base64
from typing import Optional, Dict, Any





def verify_hs256(jwt: str, secret: str, iss: Optional[str]=None, aud: Optional[str]=None, leeway: int=60) -> Dict[str, Any]:
    try:
        header_b64, payload_b64, sig_b64 = jwt.split('.')
    except ValueError:
        raise ValueError("invalid token format")
    header = json.loads(_b64url_decode(header_b64).decode('utf-8'))
    if header.get("alg") != "HS256":
        raise ValueError("unsupported alg")
    payload = json.loads(_b64url_decode(payload_b64).decode('utf-8'))
    signing_input = f"{header_b64}.{payload_b64}".encode('utf-8')
    expected = hmac.new(secret.encode('utf-8'), signing_input, hashlib.sha256).digest()
    sig = _b64url_decode(sig_b64)
    if not hmac.compare_digest(expected, sig):
        raise ValueError("invalid signature")
    now = int(time.time())
    if "nbf" in payload and now + leeway < int(payload["nbf"]):
        raise ValueError("token not yet valid")
    if "exp" in payload and now - leeway > int(payload["exp"]):
        raise ValueError("token expired")
    if iss is not None and payload.get("iss") != iss:
        raise ValueError("invalid issuer")
    if aud is not None:
        aud_claim = payload.get("aud")
        if isinstance(aud_claim, (list, tuple, set)):
            if aud not in aud_claim:
                raise ValueError("invalid audience")
        else:
            if aud_claim != aud:
                raise ValueError("invalid audience")
    return payload
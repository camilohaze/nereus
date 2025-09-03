from libs.security.crypto_utils import b64url_decode as _b64url_decode

import base64, json, time, hmac, hashlib
from services.api_gateway.security import load_security, _b64url_decode

def _b64url_encode(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip('=')

def _mk_token(secret_b64url:str, claims:dict)->str:
    header = _b64url_encode(json.dumps({"alg":"HS256","typ":"JWT"}).encode())
    payload = _b64url_encode(json.dumps(claims).encode())
    signing_input = f"{header}.{payload}".encode()
    key = _b64url_decode(secret_b64url)
    sig = _b64url_encode(hmac.new(key, signing_input, hashlib.sha256).digest())
    return f"{header}.{payload}.{sig}"

def test_jwt_and_ratelimit():
    jwt, rl = load_security()
    tok = _mk_token(open("data/configs/api_security.yaml","r",encoding="utf-8").read().split("secret_b64url:")[1].split('\n')[0].strip().strip('"'), {"exp": int(time.time())+60})
    assert jwt.verify(tok)["ok"] is True
    # rate limiter: 1 solicitud debe pasar, simular muchas para agotar bucket
    allowed = sum(1 for _ in range(rl.burst) if rl.allow("1.2.3.4", "/test"))
    assert allowed >= 1

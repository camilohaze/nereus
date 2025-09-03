"""Nereus lib module: libs/security/jwt_simple.py. Auto-added docstring to improve coverage."""
import os, time, hmac, hashlib, base64, json
SECRET = os.getenv("JWT_SECRET", "nereus-dev-secret")

def _b64e(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")

def _b64d(s: str) -> bytes:
    pad = "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)

def issue(sub: str, exp_s: int = 3600, role: str = "operator") -> str:
    header = {"alg":"HS256","typ":"JWT"}
    payload = {"sub": sub, "exp": int(time.time())+exp_s, "role": role}
    h = _b64e(json.dumps(header).encode()); p = _b64e(json.dumps(payload).encode())
    msg = f"{h}.{p}".encode()
    sig = hmac.new(SECRET.encode(), msg, hashlib.sha256).digest()
    return f"{h}.{p}.{_b64e(sig)}"

def verify(token: str) -> dict:
    try:
        h,p,s = token.split(".")
        msg = f"{h}.{p}".encode()
        sig = _b64d(s)
        calc = hmac.new(SECRET.encode(), msg, hashlib.sha256).digest()
        if not hmac.compare_digest(sig, calc):
            raise ValueError("Firma inválida")
        payload = json.loads(_b64d(p))
        if int(time.time()) > int(payload.get("exp",0)):
            raise ValueError("Token expirado")
        return payload
    except Exception as e:
        raise ValueError(str(e))

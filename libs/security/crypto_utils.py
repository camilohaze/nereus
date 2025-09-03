import base64

def b64url_decode(s: str) -> bytes:
    if s is None:
        return b""
    pad = '=' * (-len(s) % 4)
    try:
        return base64.urlsafe_b64decode((s + pad).encode() if isinstance(s, str) else s)
    except Exception:
        return b''

def b64url_encode(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip('=')

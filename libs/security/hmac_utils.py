import hmac, hashlib
from .crypto_utils import b64url_decode, b64url_encode

def hmac_sha256(data: bytes, secret_b64url: str) -> str:
    key = b64url_decode(secret_b64url or '')
    mac = hmac.new(key, data, hashlib.sha256).digest()
    return b64url_encode(mac)

def hmac_sha256_verify(data: bytes, sig_b64url: str, secret_b64url: str) -> bool:
    expected = hmac_sha256(data, secret_b64url)
    return hmac.compare_digest(expected, sig_b64url)

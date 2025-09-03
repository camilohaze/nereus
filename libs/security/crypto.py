from __future__ import annotations

"""Nereus lib module: libs/security/crypto.py. Auto-added docstring to improve coverage."""

import base64, json
from typing import Any, Dict, Union

try:
    from nacl.public import PrivateKey, PublicKey, SealedBox
    HAVE_NACL = True
except Exception:  # pragma: no cover
    HAVE_NACL = False

def gen_keypair()->dict:
    if not HAVE_NACL:
        raise RuntimeError("PyNaCl no instalado")
    sk = PrivateKey.generate()
    pk = sk.public_key
    return {
        "private_key_b64": base64.b64encode(bytes(sk)).decode("ascii"),
        "public_key_b64" : base64.b64encode(bytes(pk)).decode("ascii"),
    }

def encrypt_for(pubkey_b64: str, obj: Union[Dict[str,Any], list, str, int, float, None])->str:
    if not HAVE_NACL:
        raise RuntimeError("PyNaCl no instalado")
    pk = PublicKey(base64.b64decode(pubkey_b64))
    box = SealedBox(pk)
    pt = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    ct = box.encrypt(pt)
    return base64.b64encode(ct).decode("ascii")

def decrypt_from(privkey_b64: str, b64cipher: str):
    if not HAVE_NACL:
        raise RuntimeError("PyNaCl no instalado")
    sk = PrivateKey(base64.b64decode(privkey_b64))
    box = SealedBox(sk)
    pt = box.decrypt(base64.b64decode(b64cipher))
    return json.loads(pt.decode("utf-8"))

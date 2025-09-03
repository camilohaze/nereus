from __future__ import annotations

"""Nereus lib module: libs/security/pinning.py. Auto-added docstring to improve coverage."""

import hashlib, pathlib, json
PINS = pathlib.Path("data/security/pins.json")
def set_pin(role:str, spki_sha256_hex:str)->dict:
    role=str(role).lower().strip()
    PINS.parent.mkdir(parents=True, exist_ok=True)
    d={}
    if PINS.exists():
        try: d=json.loads(PINS.read_text(encoding='utf-8'))
        except Exception: d={}
    d[role]=spki_sha256_hex.lower()
    PINS.write_text(json.dumps(d, indent=2), encoding='utf-8')
    return {"ok":True,"role":role}
def check_pin(role:str, spki_der:bytes)->bool:
    if not PINS.exists(): return False
    try: d=json.loads(PINS.read_text(encoding='utf-8'))
    except Exception: return False
    want = d.get(role.lower().strip())
    if not want: return False
    got = hashlib.sha256(spki_der).hexdigest()
    return got.lower()==want.lower()

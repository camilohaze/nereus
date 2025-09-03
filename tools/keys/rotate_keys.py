
#!/usr/bin/env python3
from libs.security.crypto import gen_keypair
import json, time, sys, pathlib

KEYS = pathlib.Path("data/keys/ingestor_keys.json")
KEYS.parent.mkdir(parents=True, exist_ok=True)

pair = gen_keypair()
kid = f"k{int(time.time())}"
obj = {}
if KEYS.exists():
    obj = json.loads(KEYS.read_text(encoding="utf-8"))

obj[kid] = {"public_key_b64": pair["public_key_b64"], "private_key_b64": pair["private_key_b64"], "created_ts": time.time()}
obj["current"] = {"key_id": kid, "public_key_b64": pair["public_key_b64"]}
KEYS.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"ok": True, "key_id": kid}, indent=2))

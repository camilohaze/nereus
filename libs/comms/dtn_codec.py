"""Nereus lib module: libs/comms/dtn_codec.py. Auto-added docstring to improve coverage."""
import json, zlib

def delta_encode(prev: dict, curr: dict) -> bytes:
    delta = {k: v for k, v in curr.items() if prev.get(k) != v}
    raw = json.dumps(delta, separators=(',',':')).encode("utf-8")
    return zlib.compress(raw, level=6)

def delta_decode(prev: dict, blob: bytes) -> dict:
    data = json.loads(zlib.decompress(blob).decode("utf-8"))
    out = prev.copy()
    out.update(data)
    return out

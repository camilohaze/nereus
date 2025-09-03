
import zlib, json, time

class DeltaEncoder:
    def __init__(self):
        self._last = {}

    def encode(self, record: dict) -> bytes:
        # delta por clave
        delta = {}
        for k,v in record.items():
            if self._last.get(k) != v:
                delta[k] = v
        self._last.update(delta)
        raw = json.dumps({"t": time.time(), "d": delta}, separators=(",",":")).encode("utf-8")
        return zlib.compress(raw, 6)

    def decode(self, blob: bytes) -> dict:
        obj = json.loads(zlib.decompress(blob).decode("utf-8"))
        self._last.update(obj["d"])
        return dict(self._last)

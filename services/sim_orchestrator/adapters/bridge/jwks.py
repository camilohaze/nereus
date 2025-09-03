
import time, base64, httpx, threading
from typing import Dict, Any

class JWKSCache:
    def __init__(self, url: str, ttl: int = 300):
        self.url = url; self.ttl = ttl
        self._lock = threading.Lock()
        self._data = None; self._exp = 0
    def get(self) -> Dict[str, Any]:
        now = time.time()
        with self._lock:
            if self._data and now < self._exp:
                return self._data
            with httpx.Client(timeout=5) as c:
                r = c.get(self.url); r.raise_for_status()
                self._data = r.json(); self._exp = now + self.ttl
                return self._data

def b64url_decode(data: str) -> bytes:
    pad = '=' * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + pad)

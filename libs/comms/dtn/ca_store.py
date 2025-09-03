"""Nereus lib module: libs/comms/dtn/ca_store.py. Auto-added docstring to improve coverage."""

import hashlib, time
from typing import Dict
class CAStore:
    def __init__(self, ttl_s:int=86400):
        self.ttl = ttl_s; self._store: Dict[str,float] = {}
    def _gc(self, now:float):
        drop=[h for h,t in self._store.items() if now - t > self.ttl]
        for h in drop: self._store.pop(h, None)
    def seen(self, payload: bytes)->bool:
        now = time.time(); h = hashlib.sha256(payload).hexdigest()
        self._gc(now)
        if h in self._store: self._store[h] = now; return True
        self._store[h] = now; return False

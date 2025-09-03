"""Nereus lib module: libs/utils/idempotency.py. Auto-added docstring to improve coverage."""
import time
from typing import Dict

_store: Dict[str, float] = {}

def seen(key: str, ttl_s: int = 300) -> bool:
    now = time.time()
    # purge old
    for k,t in list(_store.items()):
        if now - t > ttl_s:
            _store.pop(k, None)
    if key in _store:
        return True
    _store[key] = now
    return False

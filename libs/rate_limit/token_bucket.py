"""Nereus lib module: libs/rate_limit/token_bucket.py. Auto-added docstring to improve coverage."""
import time
from typing import Dict, Tuple

class TokenBucket:
    def __init__(self, rate_per_s: float, burst: int):
        self.rate = float(rate_per_s)
        self.capacity = int(burst)
        self.tokens = float(burst)
        self.last = time.monotonic()

    def allow(self) -> bool:
        now = time.monotonic()
        elapsed = now - self.last
        self.last = now
        self.tokens = min(self.capacity, self.tokens + elapsed*self.rate)
        if self.tokens >= 1.0:
            self.tokens -= 1.0
            return True
        return False

_buckets: Dict[str, TokenBucket] = {}

def check(key: str, rate_per_s: float=10.0, burst: int=20) -> bool:
    b = _buckets.get(key)
    if b is None:
        b = TokenBucket(rate_per_s, burst)
        _buckets[key] = b
    return b.allow()

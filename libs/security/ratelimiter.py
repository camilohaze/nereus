import time, os
from typing import Tuple

# Simple in-process token bucket (dev). For prod prefer Redis-backed variant.
RATE_LIMIT_DEFAULT = os.getenv("RATE_LIMIT_DEFAULT","60/min")

def _parse(spec: str) -> Tuple[int, int]:
    # '60/min' -> (60, 60)
    n, per = spec.split("/")
    n = int(n); window = 60 if per.startswith("min") else 1
    return n, window

class Bucket:
    def __init__(self, limit_spec: str):
        self.limit, self.window = _parse(limit_spec)
        self.reset_at = int(time.time()) + self.window
        self.tokens = self.limit

    def allow(self) -> bool:
        now = int(time.time())
        if now >= self.reset_at:
            self.tokens = self.limit
            self.reset_at = now + self.window
        if self.tokens <= 0:
            return False
        self.tokens -= 1
        return True

buckets = {}

def allow(key: str, spec: str = None) -> bool:
    spec = spec or RATE_LIMIT_DEFAULT
    b = buckets.get(key) or Bucket(spec); buckets[key] = b
    return b.allow()

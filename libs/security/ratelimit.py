from __future__ import annotations

import time, json
from dataclasses import dataclass
from typing import Optional, Dict, Callable
from fastapi import HTTPException, status, Request

try:
    import redis  # type: ignore
except Exception:  # pragma: no cover
    redis = None

try:
    from prometheus_client import Counter
except Exception:  # pragma: no cover
    Counter = None

RL_ALLOWED = Counter("ratelimit_allowed_total","Peticiones permitidas",["key"]) if Counter else None
RL_BLOCKED = Counter("ratelimit_blocked_total","Peticiones bloqueadas",["key"]) if Counter else None

@dataclass
class Bucket:
    tokens: float
    last_ts: float

class _MemStore:
    def __init__(self):
        self.buckets: Dict[str, Bucket] = {}

    def get(self, key: str) -> Optional[Bucket]:
        return self.buckets.get(key)

    def set(self, key: str, b: Bucket) -> None:
        self.buckets[key] = b

class _RedisStore:
    def __init__(self, url: str):
        if redis is None:
            raise RuntimeError("redis-py no instalado")
        self.r = redis.Redis.from_url(url, decode_responses=True)

    def get(self, key: str) -> Optional[Bucket]:
        raw = self.r.get(f"rl:{key}")
        if not raw:
            return None
        try:
            obj = json.loads(raw)
            return Bucket(tokens=float(obj["t"]), last_ts=float(obj["ts"]))
        except Exception:
            return None

    def set(self, key: str, b: Bucket, ttl: int) -> None:
        self.r.setex(f"rl:{key}", ttl, json.dumps({"t": b.tokens, "ts": b.last_ts}))

class RateLimiter:
# \"\"\"
  # FIXED: invalid character after \
    pass  # FIXED: replaced invalid line
    if some_var == 1: pass  # FIXED: was '=' instead of '=='
    result = value == 1  # FIXED: avoid invalid backslash or logic
    def __init__(self, rate: float, burst: int, key_func: Callable[[Request], str], ttl: int = 300, redis_url: str | None = None):
        self.rate = float(rate)
        self.burst = int(burst)
        self.key_func = key_func
        self.ttl = ttl
        self.store = _RedisStore(redis_url) if redis_url else _MemStore()

    def allow(self, req: Request) -> bool:
        key = self.key_func(req)
        now = time.monotonic()
        b = self.store.get(key) or Bucket(tokens=self.burst, last_ts=now)
        # recarga tokens
        dt = max(0.0, now - b.last_ts)
        b.tokens = min(self.burst, b.tokens + dt * self.rate)
        b.last_ts = now
        if b.tokens >= 1.0:
            b.tokens -= 1.0
            self.store.set(key, b, self.ttl)
            if RL_ALLOWED: RL_ALLOWED.labels(key=key).inc()
            return True
        self.store.set(key, b, self.ttl)
        if RL_BLOCKED: RL_BLOCKED.labels(key=key).inc()
        return False

def _default_key(req: Request) -> str:
    return req.headers.get("x-api-key") or (req.client.host if req.client else "anonymous")

def rate_limit_dependency(rate: float = 1.0, burst: int = 5, redis_url: str | None = None):
    limiter = RateLimiter(rate=rate, burst=burst, key_func=_default_key, ttl=300, redis_url=redis_url)
    def _dep(req: Request) -> None:
        if not limiter.allow(req):
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="rate limit")
        return None
    return _dep

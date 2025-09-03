import os, time
from typing import Tuple
try:
    import redis
except Exception as e:
    redis = None

REDIS_URL = os.getenv("REDIS_URL","redis://service_redis:6379/0")
RATE_LIMIT_DEFAULT = os.getenv("RATE_LIMIT_DEFAULT","60/min")

def _parse(spec: str) -> Tuple[int,int]:
    n, per = spec.split("/")
    n = int(n); window = 60 if per.startswith("min") else 1
    return n, window

def allow(key: str, spec: str = None) -> bool:
    spec = spec or RATE_LIMIT_DEFAULT
    limit, window = _parse(spec)
    if redis is None:
        # fallback to in-proc if module not available
        from libs.security.ratelimiter import allow as local_allow
        return local_allow(key, spec)
    r = redis.from_url(REDIS_URL)
    pipe = r.pipeline()
    now = int(time.time())
    bucket = f"rl:{key}:{now//window}"
    pipe.incr(bucket, 1)
    pipe.expire(bucket, window+1)
    count, _ = pipe.execute()
    return int(count) <= limit

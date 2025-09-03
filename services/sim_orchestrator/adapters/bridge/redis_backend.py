
import os, time, json
from typing import Optional
try:
    import redis  # redis-py
except Exception:
    redis = None

class RedisClient:
    def __init__(self, url: Optional[str] = None):
        self.url = url or os.getenv("REDIS_URL")
        if not redis or not self.url:
            self.client = None
        else:
            self.client = redis.Redis.from_url(self.url, decode_responses=True)
    def ok(self): return self.client is not None

class DistributedQuota:
    """Cuotas por API-Key por minuto usando Redis INCR + EXPIRE."""
    def __init__(self, r: RedisClient, namespace: str = "sim:quota"):
        self.r = r
        self.ns = namespace
    def allow(self, api_key: str, limit_per_min: int) -> bool:
        if not self.r.ok(): return True  # fallback: handled by in-memory quota
        now = int(time.time())//60
        key = f"{self.ns}:{api_key}:{now}"
        cnt = self.r.client.incr(key)
        if cnt == 1:
            self.r.client.expire(key, 90)  # 1.5 minutos
        return cnt <= limit_per_min

class DistributedSemaphore:
    """Semáforo distribuido simple con Redis (tokens enteros)."""
    LUA_ACQUIRE = """    local k = KEYS[1]    local v = redis.call('GET', k)    if not v then return -1 end    v = tonumber(v)    if v > 0 then        redis.call('DECR', k)        return v-1    else        return -2    end    """
    LUA_RELEASE = """    local k = KEYS[1]    local cap = tonumber(ARGV[1])    local v = tonumber(redis.call('GET', k) or cap)    if v < cap then        v = v + 1        redis.call('SET', k, v)        return v    else        return v    end    """
    def __init__(self, r: RedisClient, name: str = "sim:sema", capacity: int = 1):
        self.r = r
        self.key = name
        self.capacity = int(capacity)
        if self.r.ok():
            self.r.client.setnx(self.key, self.capacity)
            self._acq = self.r.client.register_script(self.LUA_ACQUIRE)
            self._rel = self.r.client.register_script(self.LUA_RELEASE)
    def acquire(self, wait_seconds: int = 0) -> bool:
        if not self.r.ok(): return False
        # intento inmediato
        rv = int(self._acq(keys=[self.key], args=[]))
        if rv >= 0: return True
        if wait_seconds <= 0: return False
        # espera activa limitada (cola ligera; evita 429 si hay liberación cercana)
        end = time.time() + wait_seconds
        while time.time() < end:
            time.sleep(0.2)
            rv = int(self._acq(keys=[self.key], args=[]))
            if rv >= 0: return True
        return False
    def release(self):
        if not self.r.ok(): return
        self._rel(keys=[self.key], args=[str(self.capacity)])

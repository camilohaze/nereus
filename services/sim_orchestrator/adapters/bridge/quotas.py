
import time
import os
from .redis_backend import RedisClient, DistributedQuota as RQuota
from typing import Dict, Tuple

class QuotaManager:
    def __init__(self, default_per_min: int = 120):
        self.default=default_per_min
        self.rules: Dict[str,int] = {}
        self.usage: Dict[Tuple[str,int], int] = {}
    def configure(self, cfg: str):
        for part in (cfg or "").split(","):
            if not part.strip(): continue
            k,v = part.split("="); self.rules[k.strip()] = int(v.strip())
        if "default" not in self.rules: self.rules["default"]=self.default
    def allowed(self, key: str) -> bool:
        now = int(time.time()//60)
        k = (key or "default", now)
        limit = self.rules.get(key or "default", self.default)
        used = self.usage.get(k, 0)
        if used >= limit: return False
        self.usage[k]=used+1; return True


def allow_with_redis(api_key: str, default_limit_per_min: int) -> bool:
    """Si REDIS_URL está configurado, usa cuota distribuida; si no, fallback al in-memory de este módulo."""
    try:
        limit_map = os.getenv("QUOTA_PER_MIN_BY_KEY","default={}".format(default_limit_per_min))
        # leer limite para api_key (mismo formato que el in-memory)
    except Exception:
        limit_map = f"default={default_limit_per_min}"
    r = RedisClient()
    if r.ok():
        # buscar límite específico
        limit = default_limit_per_min
        try:
            pairs = dict([p.split('=') for p in limit_map.split(',') if '=' in p])
            limit = int(pairs.get(api_key, pairs.get('default', default_limit_per_min)))
        except Exception:
            pass
        rq = RQuota(r)
        return rq.allow(api_key, limit)
    # fallback: usa el allow() existente
    return allow(api_key, default_limit_per_min)

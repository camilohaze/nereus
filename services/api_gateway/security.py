from libs.security.crypto_utils import b64url_decode as _b64url_decode

import time, base64, hmac, hashlib, json, threading, collections, ipaddress, os, yaml

CFG = "data/configs/api_security.yaml"





class JWT:
    def __init__(self, secret_b64url: str, leeway_s: int = 30):
        self.key = _b64url_decode(secret_b64url)
        self.leeway = int(leeway_s)
    def verify(self, token: str) -> dict:
        try:
            header, payload, sig = token.split('.')
            b = f"{header}.{payload}".encode()
            expect = base64.urlsafe_b64encode(hmac.new(self.key, b, hashlib.sha256).digest()).rstrip(b'=')
            if expect.decode() != sig:
                return {"ok": False, "error": "bad_signature"}
            data = json.loads(base64.urlsafe_b64decode(payload + '=' * (-len(payload) % 4)))
            now = int(time.time())
            if "exp" in data and now > int(data["exp"]) + self.leeway:
                return {"ok": False, "error": "expired"}
            return {"ok": True, "claims": data}
        except Exception as e:
            return {"ok": False, "error": str(e)}

class TokenBucket:
    def __init__(self, rate_per_minute:int, burst:int):
        self.rate = float(rate_per_minute)/60.0
        self.capacity = float(burst)
        self.tokens = float(burst)
        self.lock = threading.Lock()
        self.last = time.time()
    def allow(self)->bool:
        with self.lock:
            now = time.time()
            self.tokens = min(self.capacity, self.tokens + (now - self.last)*self.rate)
            self.last = now
            if self.tokens >= 1.0:
                self.tokens -= 1.0
                return True
            return False

class RateLimiter:
    def __init__(self, per_min:int, burst:int, key_by:str="ip+route"):
        self.per_min = per_min; self.burst = burst; self.key_by = key_by
        self.buckets = collections.defaultdict(lambda: TokenBucket(per_min, burst))
    def key(self, ip:str, route:str)->str:
        if self.key_by=="ip": return ip
        if self.key_by=="route": return route
        return f"{ip}:{route}"
    def allow(self, ip:str, route:str)->bool:
        return self.buckets[self.key(ip,route)].allow()

def load_security():
    cfg = yaml.safe_load(open(CFG,"r",encoding="utf-8"))
    jwt = JWT(cfg["jwt"]["secret_b64url"], cfg["jwt"].get("leeway_s",30))
    rl  = RateLimiter(cfg["ratelimit"]["bucket_per_minute"], cfg["ratelimit"]["burst"], cfg["ratelimit"].get("key_by","ip+route"))
    return jwt, rl
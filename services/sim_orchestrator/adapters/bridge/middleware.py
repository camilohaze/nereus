
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import PlainTextResponse
from fastapi import Request
import time, threading
class BodySizeLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_bytes: int): super().__init__(app); self.max_bytes=max_bytes
    async def dispatch(self, request: Request, call_next):
        if request.method in ("POST","PUT","PATCH"):
            body=await request.body()
            if len(body)>self.max_bytes: return PlainTextResponse("Payload too large", status_code=413)
            async def receive(): return {"type":"http.request","body":body,"more_body":False}
            request._receive = receive
        return await call_next(request)
class TokenBucketLimiter(BaseHTTPMiddleware):
    def __init__(self, app, rps: float, burst: int):
        super().__init__(app)
        self.rps=rps; self.burst=burst
        self.buckets={}; self.lock=threading.Lock()
    def _take(self, key: str) -> bool:
        now=time.time()
        with self.lock:
            tokens, last = self.buckets.get(key, (self.burst, now))
            tokens = min(self.burst, tokens + (now-last)*self.rps)
            if tokens < 1.0:
                self.buckets[key]=(tokens, now); return False
            self.buckets[key]=(tokens-1.0, now); return True
    async def dispatch(self, request: Request, call_next):
        key = request.headers.get("X-API-Key") or request.client.host
        if not self._take(key): return PlainTextResponse("Rate limit exceeded", status_code=429)
        return await call_next(request)

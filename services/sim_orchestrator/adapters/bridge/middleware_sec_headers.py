
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, enable_hsts=False):
        super().__init__(app); self.hsts=enable_hsts
    async def dispatch(self, request: Request, call_next):
        resp = await call_next(request)
        resp.headers['X-Content-Type-Options'] = 'nosniff'
        resp.headers['X-Frame-Options'] = 'DENY'
        resp.headers['Referrer-Policy'] = 'no-referrer'
        resp.headers['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
        if self.hsts:
            resp.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return resp

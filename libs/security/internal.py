from typing import Iterable, Optional
from fastapi import Request, HTTPException
import os

def _is_exempt(path: str, exempt_paths: Iterable[str]) -> bool:
    for p in exempt_paths or []:
        if path == p or (p.endswith("*") and path.startswith(p[:-1])):
            return True
    return False

def install_internal_auth(app, exempt_paths: Optional[list[str]] = None):
    """Requiere `X-Internal-Auth: 1` para TODAS las rutas, salvo 'exempt_paths'.
    En DEV, si `ALLOW_INSECURE_DEV=1`, se permite sin header.
    """
    allow_dev = os.getenv("ALLOW_INSECURE_DEV", "0") == "1"
    @app.middleware("http")
    async def _guard(req: Request, call_next):
        if allow_dev or _is_exempt(req.url.path, exempt_paths or []):
            return await call_next(req)
        if req.headers.get("x-internal-auth") != "1":
            raise HTTPException(status_code=401, detail="gateway auth required")
        return await call_next(req)

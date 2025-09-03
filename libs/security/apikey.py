from __future__ import annotations

import os, hmac
from fastapi import Header, HTTPException, status

def _consttime_eq(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))

def get_api_key(x_api_key: str | None = Header(default=None)) -> str:
    expected = os.getenv("API_KEY","").strip()
    if not expected:
        # si no se configuró clave, el sistema opera en modo abierto (dev)
        return x_api_key or ""
    if not x_api_key or not _consttime_eq(x_api_key, expected):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid api key")
    return x_api_key

def require_auth(key: str = None) -> None:
    # se usa como dependencia de nivel router/endpoint; si get_api_key falló, no llega aquí
    return None

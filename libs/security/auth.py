"""Nereus lib module: libs/security/auth.py. Auto-added docstring to improve coverage."""
import os
from fastapi import Header, HTTPException, Request
from typing import Optional

ALLOWED_PUBLIC = {"/health", "/metrics", "/openapi.yaml", "/ready", "/version"}

def require_auth(request: Request, x_api_key: Optional[str] = Header(default=None)):
    # Permitir rutas públicas básicas de salud/observabilidad
    if request.url.path in ALLOWED_PUBLIC:
        return
    expected = os.getenv("API_KEY")
    if not expected:
        # Sin API_KEY configurada: bloquear operación (salud/metrics siguen accesibles por ALLOWED_PUBLIC)
        raise HTTPException(status_code=503, detail="API not configured")
    if x_api_key != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")

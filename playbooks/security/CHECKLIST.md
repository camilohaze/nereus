# CHECKLIST – libs/security

## Componentes
- **API Key** (`get_api_key`, `require_auth`): autorización por `X-API-Key` (si `API_KEY` en env; si vacío → modo abierto dev).
- **RBAC** (`RoleChecker(['admin', ...])`): compara contra `X-Roles: admin,ops`.
- **ABAC** (`abac_check(subject, resource, action, policy_fn)`): verificación por política de función.
- **Rate limiting** (`RateLimiter`, `rate_limit_dependency(rate, burst, redis_url?)`): token bucket con almacenamiento **Redis** o memoria local; métricas `ratelimit_allowed_total`, `ratelimit_blocked_total`.

## Uso típico
```py
from fastapi import FastAPI, Depends
from libs.security import get_api_key, require_auth, RoleChecker, rate_limit_dependency

app = FastAPI(dependencies=[Depends(require_auth)])  # exige API key si `API_KEY` está definida

@app.get("/admin", dependencies=[Depends(RoleChecker(["admin"]))])
def admin_panel(): return {"ok": True}

@app.post("/v1/heavy", dependencies=[Depends(rate_limit_dependency(rate=5, burst=20, redis_url=os.getenv("REDIS_URL","")))])
def heavy_job(): return {"queued": True}
```

## Variables .env
- `API_KEY=` (vacía en dev; **no** subir claves reales al repo)
- `REDIS_URL=` (opcional; si vacío → rate limit local por proceso)

## Notas
- `RBAC` y `ABAC` son complementarios; usa RBAC para permisos estáticos y ABAC para reglas contextuales.
- Para auditoría, registra `X-Request-ID` (de `libs.observability`) junto con decisiones RBAC/ABAC.

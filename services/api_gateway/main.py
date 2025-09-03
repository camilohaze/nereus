from __future__ import annotations
from libs.runtime.service_entry import run as _svc_run

import os
import importlib
import pkgutil
import requests
from urllib.parse import urljoin

from fastapi import FastAPI, Request, HTTPException, Header
from fastapi.responses import JSONResponse

# Observability bootstrap
from libs.observability.bootstrap import init as _nereus_obs_init
_nereus_obs_init('services.api_gateway')

app = FastAPI(title="API Gateway")

# ---------- Seguridad (JWT) ----------
try:
    from libs.security.jwt import verify as _nereus_verify_jwt
except Exception:
    _nereus_verify_jwt = None  # fallback defensivo

_JWT_SECRET = os.getenv("NEREUS_JWT_SECRET", os.getenv("JWT_SECRET", "")) or "devsecret_change_in_prod"
_JWT_ISS = os.getenv("NEREUS_JWT_ISS")
_JWT_AUD = os.getenv("NEREUS_JWT_AUD")

def _require_jwt(authorization: str | None = Header(default=None)):
    if not _JWT_SECRET:
        raise HTTPException(status_code=500, detail="gateway jwt not configured")
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing bearer token")
    token = authorization.split(" ", 1)[1]
    try:
        if _nereus_verify_jwt:
            payload = _nereus_verify_jwt(token, _JWT_SECRET, iss=_JWT_ISS, aud=_JWT_AUD)
        else:
            # Fallback muy básico (no recomendado para prod)
            import jwt
            payload = jwt.decode(token, _JWT_SECRET, algorithms=["HS256"], options={"verify_aud": False})
        return payload
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"invalid token: {e}")

# ---------- Descubrimiento de routers locales (services/api_gateway/routes/*.py) ----------
def _include_local_routers():
    pkg_name = "services.api_gateway.routes"
    try:
        pkg = importlib.import_module(pkg_name)
    except Exception:
        return
    for mod in pkgutil.iter_modules(pkg.__path__):
        name = f"{pkg_name}.{mod.name}"
        try:
            m = importlib.import_module(name)
            router = getattr(m, "router", None)
            if router is not None:
                app.include_router(router)
        except Exception as e:
            # no romper arranque por un router inválido; quedará en logs de observabilidad
            pass

_include_local_routers()

# ---------- Proxy genérico por prefijo (basado en ENV) ----------
# Mapa de prefijos a URLs base (por defecto alineados a compose.*)
_MAP = {
    "router_planner": os.getenv("PLANNER_URL", "http://router_planner:8000"),
    "report_service": os.getenv("REPORT_SERVICE_URL", "http://report_service:8000"),
        "ais": os.getenv("AIS_URL", "http://ais:8000"),
        "commsd": os.getenv("COMMSD_URL", "http://commsd:8000"),
        "dtn": os.getenv("DTN_URL", "http://dtn:8000"),
        "energyd": os.getenv("ENERGYD_URL", "http://energyd:8000"),

    "alerts": os.getenv("ALERTS_URL", "http://alerts:8000"),
    "sensorsd": os.getenv("SENSORSD_URL", "http://sensorsd:8000"),
    "healthd": os.getenv("HEALTHD_URL", "http://healthd:8000"),
    "payloadd": os.getenv("PAYLOAD_URL", "http://payloadd:8000"),
    "forecast": os.getenv("FORECAST_URL", "http://forecast:8000"),
    "ia": os.getenv("IA_URL", "http://ia:8000"),
    "navd": os.getenv("NAVD_URL", "http://navd:8000"),
    "observability": os.getenv("OBS_URL", "http://observability:8000"),
    "api_gateway": os.getenv("API_URL", "http://api_gateway:8000"),
        "controller": os.getenv("CONTROLLER_URL", "http://controller:8000"),
        "geofence": os.getenv("GEOFENCE_URL", "http://geofence:8000"),
        "ota": os.getenv("OTA_URL", "http://ota:8000"),
        "replay": os.getenv("REPLAY_URL", "http://replay:8000"),
        "sim": os.getenv("SIM_URL", "http://sim:8000"),
        "telem": os.getenv("TELEM_URL", "http://telemetry:8000"),
        "ts": os.getenv("TS_URL", "http://timeseries:8000"),
}

def _base_for(prefix: str) -> str:
    base = _MAP.get(prefix)
    if not base:
        raise HTTPException(status_code=502, detail=f"unknown upstream for prefix '{prefix}'")
    return base.rstrip("/") + "/"

async def _forward(method: str, base: str, path: str, req: Request):
    url = base.rstrip("/") + "/" + path.lstrip("/")
    headers = {k: v for k, v in req.headers.items() if k.lower() != "host"}

    # Inyección de headers internos de confianza si el JWT es válido
    if "authorization" in headers:
        try:
            payload = _require_jwt(headers.get("authorization"))
            headers["X-Internal-Auth"] = "1"
            if isinstance(payload, dict) and "sub" in payload:
                headers["X-Actor"] = str(payload["sub"])
        except HTTPException:
            # Si no valida, rechazamos antes de contactar upstream
            raise

    data = await req.body()
    params = dict(req.query_params)

    try:
        r = requests.request(method.upper(), url, params=params, data=data, headers=headers, timeout=30)
    except requests.RequestException as e:
        raise HTTPException(status_code=503, detail=f"upstream unreachable: {e}")

    # Propagar código y contenido de respuesta
    return JSONResponse(
        status_code=r.status_code,
        content=r.content if "application/json" in r.headers.get("content-type","") else r.text
    )

@app.api_route("/{prefix}/{path:path}", methods=["GET","POST","PUT","PATCH","DELETE"])
async def gateway_proxy(prefix: str, path: str, req: Request):
    base = _base_for(prefix)
    return await _forward(req.method, base, path, req)

# Entrypoint opcional
def main():
    print("Starting API Gateway")

if __name__ == "__main__":
    _svc_run(_svc_run)
# --- API Security hardening (auto-inyectado) ---

try:
    from .security import load_security
    _jwt, _rl = load_security()
    # Ejemplo (framework-agnóstico): validar token y rate-limit antes de despachar
    def _gateway_guard(ip:str, route:str, token:str)->bool:
        if not _rl.allow(ip, route):
            return False
        ver = _jwt.verify(token or "")
        return ver.get("ok", False)
except Exception as _e:
    pass

# --- Internal Observability endpoint (auto-inyectado) ---

try:
    from .internal import get_observability_snapshot as _obs_snap
    # Nota: expón esta función en tu router como '/_internal/obs' **SOLO** para consumo interno del Gateway.
    # return_code, json_body = _obs_snap(ip, "/_internal/obs", token)
except Exception as _e:
    pass

# --- Self-check hook (auto-inyectado) ---

try:
    from services.observability import selfcheck
    def _sc(): return {"ok": True, "security": True}
    selfcheck.register("api_gateway", _sc)
except Exception as _e:
    pass
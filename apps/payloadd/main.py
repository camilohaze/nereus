from libs.runtime.service_entry import run as _svc_run
from services.observability.selfcheck import snapshot as _self_snapshot
from fastapi import FastAPI
from libs.logging.metrics import instrument_fastapi, metrics_app
from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('apps.payloadd')


app = FastAPI(title="payloadd")
app.mount("/metrics", metrics_app())


@app.get("/health")
def health(*args, **kwargs):
    """Health unificado: delega a selfcheck.snapshot()"""
    try:
        return _self_snapshot()
    except Exception:
        return {"ok": False, "reason": "selfcheck_error"}

instrument_fastapi(app, "payloadd")
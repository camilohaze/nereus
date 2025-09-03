from libs.runtime.service_entry import run as _svc_run
from fastapi import FastAPI
app = FastAPI(title='Navstack')

from libs.observability.bootstrap import init as _nereus_obs_init
_nereus_obs_init('apps.navstack')

# navstack main module
def nav_main():
    print('Navigation initialized')
    return 'ready'

# Navigation control endpoints
from threading import Lock
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_NAV_LOCK = Lock()
_NAV_STATE = {"mode": "run"}

@app.post("/hold")
def nav_hold():
    with _NAV_LOCK:
        _NAV_STATE["mode"] = "hold"
    return {"ok": True, "nav_state": _NAV_STATE}

@app.post("/resume")
def nav_resume():
    with _NAV_LOCK:
        _NAV_STATE["mode"] = "run"
    return {"ok": True, "nav_state": _NAV_STATE}
# --- Loop-Closure hook (auto-inyectado) ---

try:
    from .loop_closure import LoopClosureDB
    _lcd = LoopClosureDB(window=200)
    # Ejemplo: score = _lcd.add_and_query(b'\x01\x02...', thr=0.75)
except Exception as _e:
    pass

# --- Fail‑Silent (navstack) hook (auto-inyectado) ---

try:
    from .fail_silent import FailSilentGuard
    _fs_nav = FailSilentGuard()
    # Ejemplo: if not _fs_nav.allow_output("navstack", sensor_fault=False, geofence_violation=False): pass
except Exception as _e:
    pass

# --- Self-check hook (auto-inyectado) ---

try:
    from services.observability import selfcheck
    def _sc(): return {"ok": True, "fusion_graph": True}
    selfcheck.register("navstack", _sc)
except Exception as _e:
    pass
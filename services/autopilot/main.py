from libs.runtime.service_entry import run as _svc_run
from fastapi import FastAPI
app = FastAPI(title='Nereus Component')

from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('services.autopilot')

# Auto-generated entrypoint
def main():
    print('Starting module:', __name__)

if __name__ == "__main__":
    _svc_run(_svc_run)
# --- Fail‑Silent (autopilot) hook (auto-inyectado) ---

try:
    from .fail_silent import FailSilentAutopilot
    _fs_ap = FailSilentAutopilot()
    # Ejemplo: if not _fs_ap.allow_actuation(sensor_fault=False, geofence_violation=False): pass
except Exception as _e:
    pass
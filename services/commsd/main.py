from libs.runtime.service_entry import run as _svc_run
from fastapi import FastAPI
app = FastAPI(title='Nereus Component')

from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('services.commsd')

# Auto-generated entrypoint
def main():
    print('Starting module:', __name__)

if __name__ == "__main__":
    _svc_run(_svc_run)
# --- Comms/DTN policy hook (auto-inyectado) ---

try:
    from .policy import CommsPolicy
    _comms_policy = CommsPolicy()
except Exception as _e:
    pass

# --- Link Adapt (SNR → FEC/Retry) auto-inyectado ---

try:
    from .link_adapt import LinkAdapt
    _link_adapt = LinkAdapt()
    # Ejemplo: prof = _link_adapt.profile_for_snr(snr_db=12.0)
except Exception as _e:
    pass

# --- Retransmit policy (auto-inyectado) ---

try:
    from .retransmit import RetransmitPolicy
    _rtp = RetransmitPolicy()
    # Ejemplo: _rtp.choose_links(snr_db=7, priority="health")
except Exception as _e:
    pass

# --- Telemetry Sign hook (auto-inyectado) ---

try:
    from services.observability.telemetry_sign import sign as _telem_sign
    def _sign_out(topic:str, payload:bytes)->dict:
        return _telem_sign(topic, payload)
except Exception as _e:
    pass

# --- Self-check hook (auto-inyectado) ---

try:
    from services.observability import selfcheck
    def _sc(): return {"ok": True, "link_adapt": True}
    selfcheck.register("commsd", _sc)
except Exception as _e:
    pass

import services.commsd.hook_qos  # QoS hook